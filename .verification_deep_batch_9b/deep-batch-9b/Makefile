.PHONY: up down backend frontend firmware simulate doctor

up:
	docker compose up -d

down:
	docker compose down

backend:
	cd backend && python manage.py migrate && daphne config.asgi:application

frontend:
	cd frontend && npm install && npm run dev

firmware:
	cd firmware && pio run --target upload

simulate:
	iotforge simulate deep-batch-9b --count 2

doctor:
	iotforge doctor
