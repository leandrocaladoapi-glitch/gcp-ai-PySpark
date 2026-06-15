#!/bin/bash
PROJECT_ID=$1
REGION=$2
TEMP_BUCKET=$3

python streaming_ingest.py \
    --project=$PROJECT_ID \
    --region=$REGION \
    --input_topic=projects/$PROJECT_ID/topics/web-events \
    --output_table=$PROJECT_ID:bronze.web_events_raw \
    --dlq_table=$PROJECT_ID:bronze.web_events_dlq \
    --runner=DataflowRunner \
    --temp_location=gs://$TEMP_BUCKET/temp \
    --staging_location=gs://$TEMP_BUCKET/staging \
    --service_account_email=dataflow-worker-sa@$PROJECT_ID.iam.gserviceaccount.com \
    --max_num_workers=5 \
    --machine_type=n1-standard-2 \
    --experiments=use_runner_v2
