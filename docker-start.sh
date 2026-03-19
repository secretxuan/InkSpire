#!/bin/bash

# InkSpire Docker Environment Management Script
# This script helps manage the Docker environment for InkSpire

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOCKER_COMPOSE_FILE="$SCRIPT_DIR/docker/docker-compose.yml"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_message() {
    local color=$1
    local message=$2
    echo -e "${color}${message}${NC}"
}

# Function to check if Docker is running
check_docker() {
    if ! docker info > /dev/null 2>&1; then
        print_message "$RED" "Error: Docker is not running. Please start Docker Desktop and try again."
        exit 1
    fi
}

# Function to stop all containers
stop_containers() {
    print_message "$YELLOW" "Stopping all InkSpire containers..."
    docker-compose -f "$DOCKER_COMPOSE_FILE" down -v
    print_message "$GREEN" "All containers stopped successfully."
}

# Function to start all containers
start_containers() {
    print_message "$YELLOW" "Starting InkSpire Docker environment..."
    docker-compose -f "$DOCKER_COMPOSE_FILE" up -d --build

    # Wait for services to be healthy
    print_message "$YELLOW" "Waiting for services to be ready..."
    sleep 10

    # Run database migrations
    print_message "$YELLOW" "Running database migrations..."
    docker exec inkspire_backend alembic upgrade head

    print_message "$GREEN" "✓ All services started successfully!"
    print_message "$GREEN" "✓ Frontend: http://localhost:3000"
    print_message "$GREEN" "✓ Backend API: http://localhost:8000"
    print_message "$GREEN" "✓ API Documentation: http://localhost:8000/docs"
}

# Function to show logs
show_logs() {
    local service=$1
    if [ -z "$service" ]; then
        docker-compose -f "$DOCKER_COMPOSE_FILE" logs -f
    else
        docker-compose -f "$DOCKER_COMPOSE_FILE" logs -f "$service"
    fi
}

# Function to show status
show_status() {
    print_message "$GREEN" "InkSpire Docker Environment Status:"
    docker-compose -f "$DOCKER_COMPOSE_FILE" ps
}

# Function to restart services
restart_services() {
    print_message "$YELLOW" "Restarting InkSpire services..."
    stop_containers
    start_containers
}

# Main command handling
case "${1:-}" in
    start)
        check_docker
        start_containers
        ;;
    stop)
        stop_containers
        ;;
    restart)
        check_docker
        restart_services
        ;;
    status)
        show_status
        ;;
    logs)
        show_logs "${2:-}"
        ;;
    migrate)
        print_message "$YELLOW" "Running database migrations..."
        docker exec inkspire_backend alembic upgrade head
        ;;
    *)
        echo "InkSpire Docker Environment Management Script"
        echo ""
        echo "Usage: $0 {start|stop|restart|status|logs|migrate}"
        echo ""
        echo "Commands:"
        echo "  start    - Start all Docker containers and run migrations"
        echo "  stop     - Stop all Docker containers and remove volumes"
        echo "  restart  - Restart all Docker containers"
        echo "  status   - Show status of all containers"
        echo "  logs     - Show logs from all containers (or specify service: logs backend)"
        echo "  migrate  - Run database migrations"
        echo ""
        echo "Examples:"
        echo "  $0 start"
        echo "  $0 logs backend"
        echo "  $0 status"
        exit 1
        ;;
esac
