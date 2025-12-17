#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

import uvicorn
from api import app

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
