#! /usr/bin/env bash

# Let the DB start
python ./toolbox/backend_pre_start.py

# Run migrations
alembic upgrade head

# Create initial data in DB
python ./toolbox/initial_data.py