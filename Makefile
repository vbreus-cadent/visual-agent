default: run
export NAME := chainlit-plotly
export TAG := latest
export IMAGE_URI := $(NAME):$(TAG)
export GCP_PROJECT_ID := cadent-ai-campaign-health-dev
export REGION := us-east4

run: build
	docker run --rm -it \
		-p 8000:8000 \
		-v $$HOME/.config/gcloud/application_default_credentials.json:/home/appuser/.config/gcloud/application_default_credentials.json:ro \
		-e GOOGLE_APPLICATION_CREDENTIALS=/home/appuser/.config/gcloud/application_default_credentials.json \
        -e GOOGLE_CLOUD_PROJECT=$(GCP_PROJECT_ID) \
        -e GOOGLE_CLOUD_LOCATION=$(REGION) \
		$(IMAGE_URI)

build:
	docker build  -t $(IMAGE_URI) -f Dockerfile .
