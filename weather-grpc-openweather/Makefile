.PHONY: proto server client ui test

proto:
	python scripts/gen_proto.py

server:
	python -m weather_service.server

client:
	python client.py

ui:
	streamlit run ui/app.py

test:
	pytest -q
	