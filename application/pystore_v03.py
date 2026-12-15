from hashtables.hash_table import HashTable
import json 
from pathlib import Path 
import os
from operation_log import create_set_record, create_delete_record, append_record, replay_log, replay_valid_prefix

# python3 -m application.pystore_v03

'''
Refactoring pyStore into a class with independeent sotrage, reusable validation methdos and exception handling.
Read only mode only blocks users set and delete operations
'''

class PyStore:
    def __init__(self, log_filename=None):
        self._database = HashTable(8) 
        self._log_filename = log_filename
        self._read_only = False

    def _key_validation(self, key):
        if not isinstance(key, str):
            raise TypeError("The key has to be a string")
        else:
            return key

    def _value_validation(self, value):
        if not isinstance(value, (int, str, float)) and value is not None: #convention is to use is not None instead of != None
            raise TypeError("The value must be an integer, string, float or None")
        
        if type(value) == bool:
            raise TypeError("The value must be an integer, string, float or None, not a Boolean")
        return value 

    def set_value(self, key, value):

        if self._read_only is True:
            raise RuntimeError("Database is read-only")

        self._key_validation(key) # will throw an error if key can't be used
        self._value_validation(value)  # will throw an error if the value cannot be used

        if self._log_filename is not None: # if logging is enabled
            set_record_dictionary = create_set_record(key, value)
            append_record(self._log_filename, set_record_dictionary)

        self._database.set_value(key, value) #Now both key and value are verified add them to the hashtable

    def get_value(self, key):
        self._key_validation(key) # validating key
        return self._database.get_value(key) # Need to return the value here


    def delete_value(self, key):
        if self._read_only is True:
            raise RuntimeError("Database is read-only")
        
        self._key_validation(key)
        self._database.get_value(key) # checking key is in the table, if not then the get raises a key error

        if self._log_filename is not None:
            delete_record_dictionary = create_delete_record(key)
            append_record(self._log_filename, delete_record_dictionary)

        self._database.delete_value(key)

    def export_data(self):
        db_data_copy_dictionary = {}

        for bucket in self._database._table: #accessing each bucket
            for pair in bucket:
                key = pair[0]
                value = pair[1]
                db_data_copy_dictionary[key] = value
        return db_data_copy_dictionary

    def to_json(self):
        db_data_copy_dictionary = self.export_data()
        json_database_string = json.dumps(db_data_copy_dictionary)
        return json_database_string

    def save(self, filename):
        file_path = Path(filename) # converting to a path object
        temporary_path = file_path.with_name(
            file_path.name + ".tmp"
        )   # results in path object representing database.json.tmp, just creates a path, not a file

        json_database_string = self.to_json() 

        with open(temporary_path, "w", encoding = "utf-8") as file:
            file.write(json_database_string)
            
        os.replace(temporary_path, file_path) # move temporary file to the final file

        

    def load(self, filename):
        with open(filename, "r", encoding="utf-8") as file:
            database_json_string = file.read()
        

        db_dictionary = json.loads(database_json_string)
        if not isinstance(db_dictionary, dict):
            raise TypeError("We should have a python dictionary here")

        temp_hash_table = HashTable(8) # Creating an empty hashtable class, the get/set methods don't do validation here

        # Iterating over each key value pair in the dictionary object
        for key, value in db_dictionary.items():
            self._value_validation(value) # raises an error if not valid
            self._key_validation(key)   # raises an error if not valid
            temp_hash_table.set_value(key, value) 
        
        temp_databse_text = self.to_json()
        self._database = temp_hash_table # swappig out the original has table with the new hastable after everything has been verified
        # Now need to verify if the hashtable is empty. 

    def recover(self):
        database_as_dictionary = replay_log(self._log_filename)
        temporary_hashtable = HashTable(8) # empty hashtable

        for key, value in database_as_dictionary.items():
            temporary_hashtable.set_value(key, value)

        self._database = temporary_hashtable # replacing with the new hashtable after recovery
    
    def recover_salvage(self):
        recovered_data_dictionary, final_record_discarded = replay_valid_prefix(self._log_filename)
        temporary_hashtable = HashTable(8)

        for key, value in recovered_data_dictionary.items():
            temporary_hashtable.set_value(key, value)

        self._database = temporary_hashtable

        if final_record_discarded is True:
            self._read_only = True
        else:
            self._read_only = False # Final line not needed removing, so successful recovery and switch of readonly








'''    JSON Log File Example
{"operation": "SET", "key": "Alice", "value": 95}
{"operation": "SET", "key": "Bob", "value": 88}
{"operation": "SET", "key": "Alice", "value": 100}
{"operation": "DELETE", "key": "Bob"}
'''

'''
{'apple': 98, 'banana': 92, 'Alice': 89, 'Tyler': 11}
'''





# db1 = PyStore()
# db1.set_value("boy", 97)
# db1.set_value("bby", 97)
# db1.set_value("bobby24", 97)

# db1.save("path.txt")
# print(db1.load("path.txt"))

# dict_object = db1.load("path.txt")



# print(db1.to_json())


# source .venv/bin/activate
# python3 -m application.pystore_v03
# c