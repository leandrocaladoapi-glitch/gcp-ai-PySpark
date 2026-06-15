import argparse
import logging
import json
import apache_beam as beam
from apache_beam.options.pipeline_options import PipelineOptions
from apache_beam.options.pipeline_options import SetupOptions
from apache_beam.options.pipeline_options import StandardOptions

class ParseEvent(beam.DoFn):
    def process(self, element):
        try:
            # PubSub messages are bytes
            record = json.loads(element.decode('utf-8'))

            # Simple validation
            if 'event_id' not in record or 'timestamp' not in record:
                yield beam.pvalue.TaggedOutput('dlq', record)
            else:
                yield record
        except Exception as e:
            logging.error(f"Failed to parse element: {e}")
            yield beam.pvalue.TaggedOutput('dlq', {"raw_data": str(element), "error": str(e)})

def run(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--input_topic', required=True, help='Input PubSub topic')
    parser.add_argument('--output_table', required=True, help='Output BigQuery table')
    parser.add_argument('--dlq_table', required=True, help='Dead Letter Queue BigQuery table')

    known_args, pipeline_args = parser.parse_known_args(argv)

    pipeline_options = PipelineOptions(pipeline_args)
    pipeline_options.view_as(SetupOptions).save_main_session = True
    pipeline_options.view_as(StandardOptions).streaming = True

    with beam.Pipeline(options=pipeline_options) as p:
        messages = (p
                    | 'ReadFromPubSub' >> beam.io.ReadFromPubSub(topic=known_args.input_topic)
                    | 'ParseAndValidate' >> beam.ParDo(ParseEvent()).with_outputs('dlq', main='valid'))

        valid_events = messages.valid
        dlq_events = messages.dlq

        # Write valid events to BigQuery
        valid_events | 'WriteToBQ' >> beam.io.WriteToBigQuery(
            table=known_args.output_table,
            create_disposition=beam.io.BigQueryDisposition.CREATE_NEVER,
            write_disposition=beam.io.BigQueryDisposition.WRITE_APPEND,
            insert_retry_strategy=beam.io.gcp.bigquery_tools.RetryStrategy.RETRY_ON_TRANSIENT_ERROR
        )

        # Write failed/invalid events to DLQ
        dlq_events | 'WriteToDLQ' >> beam.io.WriteToBigQuery(
            table=known_args.dlq_table,
            create_disposition=beam.io.BigQueryDisposition.CREATE_NEVER,
            write_disposition=beam.io.BigQueryDisposition.WRITE_APPEND
        )

if __name__ == '__main__':
    logging.getLogger().setLevel(logging.INFO)
    run()
