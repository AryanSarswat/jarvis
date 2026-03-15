.PHONY: build up down logs health clean dev

build:
	docker compose build

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f

health:
	@echo "Gateway:"; curl -sf http://localhost:8000/health || echo "DOWN"
	@echo "Auth:"; curl -sf http://localhost:8001/health || echo "DOWN"
	@echo "Perception:"; curl -sf http://localhost:8002/health || echo "DOWN"
	@echo "Brain:"; curl -sf http://localhost:8003/health || echo "DOWN"
	@echo "Agents:"; curl -sf http://localhost:8004/health || echo "DOWN"
	@echo "Output Composer:"; curl -sf http://localhost:8005/health || echo "DOWN"
	@echo "Frontend:"; curl -sf http://localhost:3000 > /dev/null && echo "OK" || echo "DOWN"

clean:
	docker compose down -v --rmi local

# Start frontend dev server (hot reload) + backend services
dev:
	docker compose up -d gateway auth perception brain agents output_composer
	cd frontend && npm run dev
