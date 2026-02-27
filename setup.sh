#!/bin/bash

NO_FORMAT="\033[0m"
F_BOLD="\033[1m"
F_DIM="\033[2m"

# Postgres authentication
export PGPASSWORD='postgres'
USERNAME='postgres'
DBNAME='postgres'
HOST='database'

# Database dump properties
DUMP_FILE="PostgresDatasetV1.sql.xz"
FILE_ID="10zxsb0X2JABAyLS1CNoi7oVhGbcmAat5"

sudo chown -R 1000:1000 /workspace/backend/.venv
sudo chown -R 1000:1000 /workspace/frontend/node_modules

echo -e "\n${F_BOLD}Installing JavaScript dependencies using NPM${NO_FORMAT}"
cd /workspace/frontend
npm install

echo -e "${F_BOLD}Installing Python dependencies using UV${NO_FORMAT}"
cd /workspace/backend
uv sync

echo -e "${F_BOLD}Setting up Postgres Database${NO_FORMAT}"

TABLE_EXISTS=$(psql -h $HOST -U $USERNAME -d $DBNAME -tAc "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'weather_data');")

if [ "$TABLE_EXISTS" = "f" ]; then
    mkdir -p /workspace/backend/data && cd /workspace/backend/data
    echo -e "Table weather_data does not exist. Checking for dump file...${NO_FORMAT}"
    if [ ! -f $DUMP_FILE ]; then
        echo -e "${F_DIM}Downloading $DUMP_FILE...${NO_FORMAT}"
        uv run gdown https://drive.google.com/uc?id=$FILE_ID
    fi
    echo -e "${F_DIM}Extracting $DUMP_FILE...${NO_FORMAT}"
    xz -d -c $DUMP_FILE > PostgresDump.sql
    echo -e "${F_DIM}Importing PostgresDump.sql into database...${NO_FORMAT}"
    psql -h $HOST -U $USERNAME -d $DBNAME < PostgresDump.sql
    rm PostgresDump.sql # Clean up the extracted SQL file
else
    echo -e "${F_DIM}Table weather_data already exists, Skipping.${NO_FORMAT}"
fi


