import argparse
import logging
import json
import apache_beam as beam
from apache_beam.options.pipeline_options import (
    PipelineOptions,
    SetupOptions,
    StandardOptions,
)
import apache_beam.transforms.window as window


class ValidateEvent(beam.DoFn):
    def process(self, element):
        try:
            record = json.loads(element.decode("utf-8"))

            # Basic Schema Validation
            required_keys = {"event_id", "customer_id", "event_name", "event_timestamp"}
            if not required_keys.issubset(record.keys()):
                missing = list(required_keys - set(record.keys()))
                yield beam.pvalue.TaggedOutput(
                    "dlq",
                    {
                        "raw_payload": element.decode("utf-8"),
                        "error_message": f"Missing required fields: {missing}",
                        "processing_timestamp": beam.window.Timestamp.now().to_rfc3339(),
                    },
                )
                return

            yield record
        except Exception as e:
            yield beam.pvalue.TaggedOutput(
                "dlq",
                {
                    "raw_payload": str(element),
                    "error_message": f"JSON parsing or unknown error: {str(e)}",
                    "processing_timestamp": beam.window.Timestamp.now().to_rfc3339(),
                },
            )


def run(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_topic", required=True, help="Input PubSub topic")
    parser.add_argument("--output_table", required=True, help="Output BigQuery table")
    parser.add_argument(
        "--dlq_table", required=True, help="Dead Letter Queue BigQuery table"
    )

    known_args, pipeline_args = parser.parse_known_args(argv)

    pipeline_options = PipelineOptions(pipeline_args)
    pipeline_options.view_as(SetupOptions).save_main_session = True
    pipeline_options.view_as(StandardOptions).streaming = True

    with beam.Pipeline(options=pipeline_options) as p:
        # Read from PubSub
        raw_events = p | "ReadFromPubSub" >> beam.io.ReadFromPubSub(
            topic=known_args.input_topic
        )

        # Apply Fixed Windowing (e.g., 1 minute windows for event grouping if aggregations were needed,
        # though BQ streaming API handles elements as they arrive, windowing is good practice for streaming pipelines)
        windowed_events = raw_events | "WindowIntoMinutes" >> beam.WindowInto(
            window.FixedWindows(60)
        )

        # Validate and route
        validated = windowed_events | "ValidateEvents" >> beam.ParDo(
            ValidateEvent()
        ).with_outputs("dlq", main="valid")

        valid_events = validated.valid
        dlq_events = validated.dlq

        # Write valid events to BigQuery
        valid_events | "WriteToBQ" >> beam.io.WriteToBigQuery(
            table=known_args.output_table,
            create_disposition=beam.io.BigQueryDisposition.CREATE_NEVER,
            write_disposition=beam.io.BigQueryDisposition.WRITE_APPEND,
            insert_retry_strategy=beam.io.gcp.bigquery_tools.RetryStrategy.RETRY_ON_TRANSIENT_ERROR,
        )

        # Write failed/invalid events to DLQ
        dlq_schema = (
            "raw_payload:STRING, error_message:STRING, processing_timestamp:TIMESTAMP"
        )
        dlq_events | "WriteToDLQ" >> beam.io.WriteToBigQuery(
            table=known_args.dlq_table,
            schema=dlq_schema,
            create_disposition=beam.io.BigQueryDisposition.CREATE_IF_NEEDED,
            write_disposition=beam.io.BigQueryDisposition.WRITE_APPEND,
        )


if __name__ == "__main__":
    logging.getLogger().setLevel(logging.INFO)
    run()
