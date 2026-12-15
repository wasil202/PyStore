import json
from json import JSONDecodeError
import os

file_path = "log.json"

def create_set_record(key, value):
    '''
    Construct and return a python dictionary representing one SET operation
    '''
    message_content_dic = {}
    message_content_dic["operation"] = "SET"
    message_content_dic["key"] = key
    message_content_dic["value"] = value

    return message_content_dic 


def append_record(filename, record):
    serialised_record = json.dumps(record)

    with open(filename, "a", encoding='utf-8') as file:
        file.write(serialised_record + "\n")
        file.flush()
        os.fsync(file.fileno()) 
    



def create_delete_record(key):
    message_content_dic = {}
    message_content_dic["operation"] = "DELETE"
    message_content_dic["key"] = key
    return message_content_dic

def apply_record(database, record):
    # record is a dictionary made by create_set_recrod or delete
    # {"operation": "SET", "key": "Alice", "value": 95}

    operation = record["operation"]
    key = record["key"]

    if operation == "SET":
        value = record["value"]
        database[key] = value
    
    # {"operation": "DELETE", "key": "Alice"} 
    if operation == "DELETE":
        # Check the key is in the dictionary
        if key in database:
            del database[key]
    


'''
{"operation": "SET", "key": "Alice", "value": 95}
{"operation": "SET", "key": "Bob", "value": 88}
{"operation": "SET", "key": "Alice", "value": 100}
{"operation": "DELETE", "key": "Bob"}
'''




def replay_log(log_file_path):
    reconstructed_database_log = {}
    with open(log_file_path, "r", encoding='utf-8') as file:
        for line in file:
            line_as_dictionary = json.loads(line)
            validate_record(line_as_dictionary)
            apply_record(reconstructed_database_log, line_as_dictionary) 

    return reconstructed_database_log # returns the database log as a dictionary

''' {"operation": "SET", "key": "Alice", "value": 95} Record Example
'''



def validate_record(record_dictionary):
    if not isinstance(record_dictionary, dict):
        raise TypeError("The input record should be a dictionary")

    if "operation" not in record_dictionary:
        raise ValueError("There is no operation key in this dictionary")
    
    if record_dictionary["operation"] != "SET" and record_dictionary["operation"] != "DELETE":  # if neither is true this goes to True and True s used !=
        raise ValueError("The operation should be SET or DELETE, no other types are supported")


    if record_dictionary["operation"] == "SET":
        required_fields = {"operation", "key", "value"}
        actual_fields = set(record_dictionary.keys())

        if actual_fields != required_fields:
            raise ValueError("This record is missing some keys")


        try:
            value = record_dictionary["value"] 
        except KeyError:
            raise ValueError("The record does not have a value")

    
        if not isinstance(value, (int, str, float)) and value is not None: #convention is to use is not None instead of != None
            raise TypeError("The value must be an integer, string, float or None")

        if isinstance(value, bool):
            raise TypeError("Boolean values are not supported")

    if record_dictionary["operation"] == "DELETE":
        required_fields = {"operation", "key"}
        actual_fields = set(record_dictionary.keys())

        if actual_fields != required_fields:
            raise ValueError("This record is missing some keys")
    

    if not isinstance(record_dictionary["key"] , str):
        raise TypeError("The dictionary key should be a string")

    
def has_incomplete_final_line(filename):
    # incomplete line cannot be parsed as JSON and also lacks terminating \n in final line
    final_line = ""
    with open(filename, "r", encoding='utf-8') as file:
        for line in file:
            final_line = line # iterate through file and just save the final line
        
        if final_line == "": # file empty
            return False 

        if not final_line.endswith("\n"):
            try: # if first check passed then do the second check
                json.loads(final_line) 
            except JSONDecodeError:
                return True
            else:
                return False 

        else:
            return False


def get_final_line(file_path):
    final_line = ""
    with open(file_path, "r", encoding='utf-8') as file:
        for line in file:
            final_line = line # replaces each time and ends with the final line

    if final_line == "":
        return ""
    else:
        return final_line




def replay_valid_prefix(log_file_path):
    final_line_error = False
    previous_line= None
    valid_records = {}

    with open(log_file_path, "r", encoding='utf-8') as file: # each line is a record dictionary
        for line in file:

            if previous_line is not None:
                record = json.loads(previous_line)
                validate_record(record) # string when read so convert to dictonary
                apply_record(valid_records,record)

            previous_line = line # End of loop one line will not be process, this is the final line

        if previous_line is None: 
            # Condition for an empty file
            return ({}, final_line_error)    # the file was empty if previous line is none at end of the loop

        # PREVIOUS LINE NOW HOLDS THE FINAL LINE OF THE LOG 

        if not previous_line.endswith('\n'):  # condition for failure

            try:
                json.loads(previous_line)
                
            except JSONDecodeError:
                final_line_error = True
                return (valid_records, final_line_error) # for json decode error ignore final line and return rest of log
            
            else: # if no json decode error
                final_record = json.loads(previous_line)
                validate_record(final_record)
                apply_record(valid_records, final_record)
                return (valid_records, final_line_error) 
            
        else:
            final_line_error = False #  There is a \n at end of the line so check if the log line is valid
            final_record = json.loads(previous_line)
            validate_record(final_record)
            apply_record(valid_records, final_record)
            return (valid_records, final_line_error)


    


# append_record(temp_path, create_set_record("Alice", 89))
# append_record(temp_path, create_set_record("Bob", 109))    
# append_record(temp_path, create_delete_record("Bob"))
# append_record(temp_path, create_set_record("Tyler", 11)) 


# recovered_log_dictionary = replay_log(temp_path)    

# print(recovered_log_dictionary)

# python3 operation_log.py