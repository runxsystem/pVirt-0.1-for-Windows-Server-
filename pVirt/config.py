import os
import socket

HOSTNAME = socket.getfqdn()
# DIRECTORY
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_DIR = os.path.join(BASE_DIR, "config")
DATA_DIR = os.path.join(BASE_DIR, "data")
SESSION_DIR = os.path.join(DATA_DIR, "sessions")
# FILE
USER_FILE = os.path.join(CONFIG_DIR, "users.yaml")
DATASTORE_FILE = os.path.join(CONFIG_DIR, "datastore.yaml")
memory_test = True