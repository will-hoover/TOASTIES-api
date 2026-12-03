"""
Quickstart program for setting up and testing a local mongodb environment.
"""

import pymongo
from datetime import datetime
from pwdlib import PasswordHash

# Local parameters - change these as needed
URI = "mongodb://localhost:27017/"
DB_NAME = "toaster"
hasher = PasswordHash.recommended()

if __name__ == "__main__":
    client = pymongo.MongoClient(URI)
    db = client[DB_NAME]
    db.drop_collection("Players")
    db.drop_collection("Toasts")
    db.drop_collection("Scoresheets")
    db.drop_collection("app_settings")
    db.create_collection("Players")
    db.create_collection("Toasts")
    db.create_collection("Scoresheets")
    db.create_collection("app_settings")
    db["app_settings"].insert_one({
            "_id": "global_config",
            "admin_key": hasher.hash("Groppler Zorn"),
            "allow_player_creation": False,
        })
    db["Toasts"].insert_many([
        {
            "number": 1,
            "name": "Buttered Toast",
            "date": datetime(2021, 11, 7),
            "content": "Trash",
            "live": False
        }
    ])
    db["Players"].insert_many([
        {
            "firstName": "Will",
            "lastName": "Hoover",
            "lastToast": 11,
        },
        {
            "firstName": "Chris",
            "lastName": "Scheri",
            "lastToast": 11,
        },
        {
            "firstName": "Tom",
            "lastName": "Scheri",
            "lastToast": 11,
        },
        {
            "firstName": "Cade",
            "lastName": "Reinberger",
            "lastToast": 11,
        },
        {
            "firstName": "Zack",
            "lastName": "Buerger",
            "lastToast": 11,
        },
        {
            "firstName": "Danny",
            "lastName": "Cutbill",
            "lastToast": 11,
        },
    ])
    client.close()
    print("Success")
