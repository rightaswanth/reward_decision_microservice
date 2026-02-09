#!/usr/bin/env python3
"""
Development server runner for Reward Decision Microservice.

Usage:
    python runserver.py                    # Development mode (auto-reload)
    python runserver.py --prod             # Production mode (4 workers)
    python runserver.py --workers 8        # Custom worker count
"""

import os
import sys
import argparse
import multiprocessing


def get_worker_count():
    """Calculate optimal worker count based on CPU cores."""
    cpu_count = multiprocessing.cpu_count()
    # Gunicorn formula: (2 * cpu_count) + 1
    # For I/O bound FastAPI apps, can go higher
    return min((cpu_count * 2) + 1, 8)  # Cap at 8 for local dev


def main():
    parser = argparse.ArgumentParser(description='Run Reward Decision Microservice')
    parser.add_argument(
        '--prod',
        action='store_true',
        help='Run in production mode (multiple workers, no reload)'
    )
    parser.add_argument(
        '--workers',
        type=int,
        default=None,
        help='Number of worker processes (default: auto-calculated)'
    )
    parser.add_argument(
        '--host',
        type=str,
        default='0.0.0.0',
        help='Host to bind to (default: 0.0.0.0)'
    )
    parser.add_argument(
        '--port',
        type=int,
        default=8000,
        help='Port to bind to (default: 8000)'
    )
    
    args = parser.parse_args()
    
    # Determine worker count
    if args.workers:
        workers = args.workers
    elif args.prod:
        workers = get_worker_count()
    else:
        workers = 1  # Single worker for dev with reload
    
    # Build uvicorn command
    cmd_parts = [
        'uvicorn',
        'app.main:app',
        f'--host {args.host}',
        f'--port {args.port}',
    ]
    
    if args.prod:
        # Production settings
        cmd_parts.extend([
            f'--workers {workers}',
            '--log-level info',
            '--no-access-log',  # Use app logging instead
        ])
        print(f"🚀 Starting in PRODUCTION mode with {workers} workers...")
    else:
        # Development settings
        cmd_parts.extend([
            '--reload',
            '--log-level debug',
        ])
        print(f"🔧 Starting in DEVELOPMENT mode (auto-reload enabled)...")
    
    cmd = ' '.join(cmd_parts)
    
    print(f"📍 Server: http://{args.host}:{args.port}")
    print(f"📖 Docs: http://{args.host}:{args.port}/docs")
    print(f"🔧 Command: {cmd}\n")
    
    # Execute uvicorn
    os.system(cmd)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped by user")
        sys.exit(0)
