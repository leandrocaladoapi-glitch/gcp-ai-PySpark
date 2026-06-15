import unittest
import json
import sys
import os
import apache_beam as beam
from apache_beam.testing.test_pipeline import TestPipeline
from apache_beam.testing.util import assert_that, equal_to

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../pipelines/dataflow"))
)
from streaming_ingest import ValidateEvent  # noqa: E402


class TestDataflowStreaming(unittest.TestCase):
    def test_validate_event_success(self):
        valid_payload = json.dumps(
            {
                "event_id": "123",
                "customer_id": "abc",
                "event_name": "page_view",
                "event_timestamp": "2023-10-01T10:00:00Z",
            }
        ).encode("utf-8")

        with TestPipeline() as p:
            valid_events, dlq_events = (
                p
                | beam.Create([valid_payload])
                | beam.ParDo(ValidateEvent()).with_outputs("dlq", main="valid")
            )
            assert_that(
                valid_events,
                equal_to(
                    [
                        {
                            "event_id": "123",
                            "customer_id": "abc",
                            "event_name": "page_view",
                            "event_timestamp": "2023-10-01T10:00:00Z",
                        }
                    ]
                ),
            )


if __name__ == "__main__":
    unittest.main()
