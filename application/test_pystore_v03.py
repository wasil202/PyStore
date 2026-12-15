from pystore_v03 import PyStore
from operation_log import create_set_record, append_record
import pytest
import json
from json import JSONDecodeError
from pathlib import Path
from unittest.mock import mock_open, patch
import os


def test_valid_insertion():
    db1 = PyStore()
    db1.set_value("Logan", 98)
    assert db1.get_value("Logan") == 98 

def test_invalid_insertion():
    db1 = PyStore()
    with pytest.raises(TypeError):
        db1.set_value("Logan", False)   
    with pytest.raises(KeyError):
        db1.get_value("Logan") # Should get keyerror as this should not have been saved to the database

@pytest.fixture
def empty_database():
    return PyStore()

def test_set_value(empty_database): # For a fixture put it inside the test function
    db = empty_database
    db.set_value("Bob", 67)
    assert db.get_value("Bob") == 67

def test_update_value(empty_database):
    db = empty_database
    db.set_value("Logan", 78)
    db.set_value("Logan", 91)
    assert db.get_value("Logan") == 91

def test_isolation():
    db1 = PyStore()
    db2 = PyStore()

    db1.set_value("Yuya", 86)
    db2.set_value("Yuya", 99)

    assert db1.get_value("Yuya") == 86, "BUG - Isolation test failed, should have retrieved 2 different values for this key"
    assert db2.get_value("Yuya") == 99, "BUG - Isolation test failed, should have retrieved 2 different values for this key"


def test_missing_key():
    db = PyStore()
    db.set_value("Yuya", 80)
    with pytest.raises(KeyError):   #If the line gives the exepected error the program does not fail
        db.get_value("Yugo")

def test_delete_missing_key():
    db = PyStore()
    db.set_value("Yuto", 98)
    with pytest.raises(KeyError):
        db.delete_value("Mai")

def test_insert_integer_key():
    db = PyStore()
    with pytest.raises(TypeError):
        db.set_value(98, 23)

def test_successful_deletion():
    db = PyStore()
    db.set_value("Bobby", 78)
    db.delete_value("Bobby")
    with pytest.raises(KeyError):
        db.get_value("Bobby")

def test_storing_None(empty_database):
    db = empty_database #Don't call fixture like a function, don't need brackets
    db.set_value("Billy", None)
    assert db.get_value("Billy") is None

def test_boolean_value_rejected():
    db = PyStore()
    with pytest.raises(TypeError):
        db.set_value("Logan", False)

def test_failed_insertion_DNC_stored_value():
    db = PyStore()
    db.set_value("Goku", 97)

    with pytest.raises(TypeError):
        db.set_value("Goku", False)
    
    assert db.get_value("Goku") == 97


@pytest.mark.parametrize(     #add the variable names top inside one set of speech marks then a list of tuples for values
    "key, value",
    [
        ("yugi", 67.7),
        ("kaiba", 100),
        ("jaden", "a number"),
        ("joey", None)
    ]
)

def test_valid_results(empty_database, key, value):
    db = empty_database
    db.set_value(key, value)

    assert db.get_value(key) == value
    assert type(db.get_value(key)) == type(value)


@pytest.mark.parametrize(
    "key, value",
    [
        ("Xooma", True),
        ("Rusta Mouse", False),
        ("Bob", [1,2,3]),
        ("Dilo", {"a":1}),
        ("Dennis", (1,2))
    ]
)

def test_invalid_results(empty_database, key, value):
    db = empty_database
    with pytest.raises(TypeError):
        db.set_value(key, value)
    
    with pytest.raises(KeyError):
        db.get_value(key)


def test_pystore_automatic_resizing(empty_database):
    db = empty_database

    for i in range (30):
        key = "student " + str(i)
        value = i * 5
        db.set_value(key, value)
    
    for i in range(30):
        key = "student " + str(i)
        assert db.get_value(key) == i * 5, "The value obtained are incorrect"

def test_export_empty_database(empty_database):
    db = empty_database
    data_copy_dictionary = db.export_data()

    assert data_copy_dictionary == {}, "Should return an empty dictionary"

def test_export_multiple_entries(empty_database):
    db = empty_database
    db.set_value("banana", 10)
    db.set_value("AB", 120)
    db.set_value("BA", 101)
    data_copy_dictionary = db.export_data()

    assert data_copy_dictionary["BA"] == 101, "We did not retirve the correct value from the dictionary"
    assert data_copy_dictionary["AB"] == 120, "We did not retirve the correct value from the dictionary"
    assert data_copy_dictionary["banana"] == 10, "We did not retirve the correct value from the dictionary"

def test_export_does_not_modify_database(empty_database):
    db = empty_database
    db.set_value("banana", 10)
    db.set_value("apple", 120)

    data_copy_dictionary = db.export_data()

    assert db.get_value("banana") == 10, "unable to retrieve correct value after exporting data"
    assert db.get_value("apple") == 120, "unable to retrieve correct value after exporting data"

def test_export_independence(empty_database):
    db = empty_database
    db.set_value("Alice", 95)
    data_copy_dictionary = db.export_data()

    data_copy_dictionary["Alice"] = 20

    assert db.get_value("Alice") == 95, "The value in the database should not have changed"

def test_to_json_returns_string(empty_database):
    db = empty_database
    db_json_string = db.to_json()
    assert type(db_json_string) == str, "the json string should be a string"

def test_to_json_preserves_values(empty_database):
    db = empty_database
    db.set_value("banana", 10)
    db.set_value("apple", 120)

    db_json_string = db.to_json()   
    json_dictionary = json.loads(db_json_string)

    assert json_dictionary["banana"] == 10, "The value for the key is incorrect"
    assert json_dictionary["apple"] == 120, "The value for the key is incorrect"

def test_to_json_handles_none(empty_database):
    db = empty_database
    db.set_value("banana", None)
    
    db_json_string = db.to_json()   
    json_dictionary = json.loads(db_json_string)


    assert json_dictionary["banana"] is None, "The value for the key is incorrect"
    assert db.get_value("banana") is None, "The value for the key is incorrect"
    
@pytest.mark.skip(reason="Temprarily disabled during atomic save refactoring")
def test_save_creates_file(empty_database, tmp_path):
    file_path = tmp_path / "test.json"
    db = empty_database
    db.set_value("logan", 98)
    db.save(file_path)
    assert file_path.exists(), "The file does not exist"

@pytest.mark.skip(reason="Temprarily disabled during atomic save refactoring")
def test_save_preserves_values(empty_database, tmp_path):
    file_path = tmp_path / "test.json"
    db = empty_database   
    db.set_value("logan", 98)
    db.set_value("lulu", 918)

    db.save(file_path)
    
    with open(file_path, "r", encoding="utf-8") as file:
        json_database_string = file.read()
    
    db_dictionary = json.loads(json_database_string)
    assert db_dictionary["logan"] == 98, "Reading and deserialisation has changed the values"
    assert db_dictionary["lulu"] == 918, "Reading and deserialisation has changed the values"

@pytest.mark.skip(reason="Temprarily disabled during atomic save refactoring")
def test_save_empty_database(empty_database, tmp_path):
    file_path = tmp_path / "test.json"
    db = empty_database   
    db.save(file_path)

    with open(file_path, "r", encoding = "utf-8") as file:
        json_database_string = file.read()
    
    assert json_database_string == "{}", "We should have got a valid json object that was empty"


@pytest.mark.skip(reason="Temprarily disabled during atomic save refactoring")
def test_load_replaces_database(empty_database, tmp_path):
    file_path = tmp_path / "test.json"
    db1 = empty_database   
    db2 = PyStore()

    db1.set_value("Alice", 98)
    db1.set_value("Bob", 12)
    db2.set_value("Charlie" ,72)

    db1.save(file_path)
    db2.load(file_path)

    assert db2.get_value("Alice") == 98, "Got the wrong value"
    assert db2.get_value("Bob") == 12, "Got the wrong value"

    with pytest.raises(KeyError):
        db2.get_value("Charlie") # This is not in the dictionary so should not work


def test_failed_load_preserves_database(empty_database, tmp_path):
    file_path = tmp_path / "test.json"
    db1 = empty_database   
    db1.set_value("Alex", 87)

    invalid_dict = {"Alice": 95, "Bob": 88, "Charlie": True}
    dict_str = json.dumps(invalid_dict)

    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(dict_str)
    
    with pytest.raises(TypeError):
        db1.load(file_path)
    
    with pytest.raises(KeyError):
        db1.get_value("Charlie") # Should not have saved this 
    
    assert db1.get_value("Alex") == 87, "The oiginal value was altered"


def test_load_empty_snapshot(empty_database, tmp_path):
    file_path = tmp_path / "test.json"
    db = empty_database
    db.set_value("Cake", 67)
    db.set_value("Banana", 9)

    empty_dict = {}
    empty_dict_string = json.dumps(empty_dict)

    with open(file_path, "w", encoding='utf-8') as file:
        file.write(empty_dict_string)
    
    db.load(file_path) # now we have loaded new hashtable but need to check it is empty

    with pytest.raises(KeyError):
        db.get_value("Cake") # Should get key error as now the db is empty
    
    with pytest.raises(KeyError):
        db.get_value("Banana") # Should get key error as now the db is empty


@pytest.mark.skip(reason="Temprarily disabled during save function refactoring")
def test_save_creates_temp_file(empty_database, tmp_path):
    file_path = tmp_path / "database.json"
    temporary_file_path = tmp_path / "database.json.tmp"
    db = empty_database
    db.set_value("Cake", 67)
    db.set_value("Banana", 9)
    db.save(file_path) # database.json.tmp as temp file

    assert temporary_file_path.exists(), "the temporary file was not created by the save function"
    
    with open(temporary_file_path, "r", encoding='utf-8') as file:
        dict_object = file.read()
    
    data_temp_dic = json.loads(dict_object)

    assert data_temp_dic["Cake"] == 67, "Wrong value obtained"
    assert data_temp_dic["Banana"] == 9, "Wrong value obtained"





@pytest.mark.skip(reason="Disabled during atomic save refactoring")
def test_save_does_not_overwrite_original(empty_database, tmp_path):
    valid_dict = {"Alice": 95, "Bob": 88, "Charlie": 67}
    dict_str = json.dumps(valid_dict)

    new_data_path = tmp_path / "database.json"

    with open(new_data_path, "w", encoding="utf-8") as file:
        file.write(dict_str)
    
    db = empty_database
    db.set_value("Coke", 100)
    db.set_value("Pepsi", 81)
    db.save(new_data_path)

    # Now check that database.json.tmp contains all new data and database.json contains the original

    with open(new_data_path, "r", encoding="utf-8") as file:
        new_file_content_dic = file.read()
    
    new_file_content_dic = json.loads(new_file_content_dic) # to load it as a dictionary

    with open("database.json.tmp", "r", encoding="utf-8") as file:
        temp_file_content_dic = file.read()

    temp_file_content_dic = json.loads(temp_file_content_dic) 

    assert new_file_content_dic["Alice"] == 95, "Should have been in the temprary file"
    assert new_file_content_dic["Bob"] == 88, "Should have been in the temprary file"
    assert new_file_content_dic["Charlie"] == 67, "Should have been in the temprary file"

    assert temp_file_content_dic["Coke"] == 100, "Should have been in the new file"
    assert temp_file_content_dic["Pepsi"] == 81, "Should have been in the new file"

    with pytest.raises(KeyError):
        temp_file_content_dic["Alice"] # Should get key error



def test_atomic_save_creates_destination(empty_database, tmp_path):
    save_path = tmp_path / "database.json"
    db = empty_database
    db.set_value("banana", 38)
    db.set_value("cake", 91)
    db.save(save_path)

    assert save_path.exists(), "The final json file does not exist"
    
    with open(save_path, "r", encoding="utf-8") as file:
        database_dict = file.read()
    
    database_dict = json.loads(database_dict)

    assert database_dict["banana"] == 38, "BUG - Wrong value obtained"
    assert database_dict["cake"] == 91, "BUG - Wrong value obtained"
 

def test_atomic_save_replaces_old_snapshot(empty_database, tmp_path):
    save_path = tmp_path / "database.json"
    db = empty_database

    db.set_value("banana", 90)
    db.set_value("Cake", 25)
    db.save(save_path) 

    with open(save_path, "r", encoding="utf-8") as file:
        database_dict = file.read()
    
    database_dict = json.loads(database_dict)
    assert database_dict["banana"] == 90, "Should be in dictionary"  
    assert database_dict["Cake"] == 25, "Should be in dictionary"  

    with pytest.raises(KeyError):
        cake_value = database_dict["apple"] # should not be in dictionary


    db.set_value("apple", 80)
    db.save(save_path)

    with open(save_path, 'r', encoding='utf-8') as file:
        database_dict = file.read()

    database_dict = json.loads(database_dict)
    assert database_dict["banana"] == 90, "Should be in dictionary"  
    assert database_dict["Cake"] == 25, "Should be in dictionary"  
    assert database_dict["apple"] == 80, "Should be in dictionary"  


def test_atomic_save_removes_temp_file(empty_database, tmp_path):
    save_path = tmp_path / "database.json"
    temp_save_path = tmp_path / "database.json.tmp"

    db = empty_database
    db.set_value("cake", 82)
    db.set_value("bana", 12)
    db.save(save_path)

    assert not(temp_save_path.exists()), "The temporary save file should not exist"

def test_failed_save_preserves_snapshot(empty_database, tmp_path):
    save_path = tmp_path / "database.json"
    db = empty_database
    db.set_value("Alice", 95)

    db.save(save_path)
    db.set_value("Alice", 100)

    fake_file = mock_open() # fake file object
    fake_file.return_value.write.side_effect = OSError('Disk Full')

    with patch('builtins.open', fake_file): # when we use an open with .write inside we get the disk full error
        with pytest.raises(OSError):
            db.save(save_path)
    
    with open(save_path, "r", encoding='utf-8') as file:
        dictionary_data = file.read()
    
    dictionary_db_data = json.loads(dictionary_data)
    assert dictionary_db_data["Alice"] == 95, "The new value should not have been stored as the save failed"
        
def test_pystore_without_logging(empty_database):
    db = empty_database
    db.set_value("Cake", 90)
    assert db.get_value("Cake") == 90, "Normal functionality has broken when we added an optional logging file"

def test_pystore_with_log_filename(tmp_path):
    log_filepath = tmp_path / "log.json"
    db = PyStore(log_filepath)
    assert db._log_filename == log_filepath, "The log file name is incorrect"


def test_set_with_logging(tmp_path):
    log_filepath = tmp_path / "log.json"
    db = PyStore(log_filepath)
    db.set_value("Cake", 98)

    with open(log_filepath, "r", encoding='utf-8') as file:
        log_file_content = file.read()
        
    log_file_dictionary = json.loads(log_file_content) 

    assert log_file_dictionary["key"] == "Cake"
    assert log_file_dictionary["value"] == 98
    assert log_file_dictionary["operation"] == "SET"
    assert db.get_value("Cake") == 98


def test_invalid_set_does_not_log(tmp_path):
    log_filepath = tmp_path / "log.json"
    db = PyStore(log_filepath)

    with pytest.raises(TypeError):
        db.set_value("Cake", True)

    assert log_filepath.exists() == False, "File should not have been created as the set value failed"

def test_set_log_failure_preserves_memory(tmp_path):
    log_filepath = tmp_path / "log.json"
    db = PyStore(log_filepath)  
    db.set_value("Banana", 98)

    with patch('pystore_v03.append_record', side_effect=OSError("Logging Failure")):
        with pytest.raises(OSError): # To check for the error
            db.set_value("Cake", 98)
    
    with pytest.raises(KeyError):
        db.get_value("Cake")
    
    with patch('pystore_v03.append_record', side_effect=OSError("Logging Failure")):
        with pytest.raises(OSError):
            db.set_value("Banana", 100)

    with open(log_filepath, "r", encoding='utf-8') as file:
        log_file_list = file.readlines()
    
    log_file_dict = json.loads(log_file_list[0])
    assert log_file_dict["key"] == "Banana"
    assert log_file_dict["value"] == 98
    assert log_file_dict["operation"] == "SET"

    assert len(log_file_list) == 1, "Should only contain one log line from successful adition of banana"
    assert db.get_value("Banana") == 98, "Existing value should stay unchanged"


def test_delete_with_logging(tmp_path):
    log_filepath = tmp_path / "log.json"
    db = PyStore(log_filepath)  
    db.set_value("Banana", 98)
    db.delete_value("Banana")    

    with open(log_filepath, "r", encoding='utf-8') as file:
        log_data_list = file.readlines()
    
    delete_line_dictionary = json.loads(log_data_list[-1])

    assert delete_line_dictionary["operation"] == "DELETE"
    assert delete_line_dictionary["key"] == "Banana"
    
    with pytest.raises(KeyError):
        db.get_value("Banana")

def test_invalid_delete_does_not_log(tmp_path):
    log_filepath = tmp_path / "log.json"
    db = PyStore(log_filepath)  
    db.set_value("Banana", 98)

    with pytest.raises(KeyError):
        db.delete_value("Apple")
    
    with open(log_filepath ,"r", encoding='utf-8') as file:
        log_list = file.readlines()

    set_line_dict = json.loads(log_list[0])

    assert len(log_list) == 1, "Should only be one entry in the log as delete failed"
    assert set_line_dict["key"] == "Banana"
    assert set_line_dict["operation"] == "SET"
    assert set_line_dict["value"] == 98

def test_delete_log_failure_preserves_memory(tmp_path):
    log_filepath = tmp_path / "log.json"
    db = PyStore(log_filepath)  
    db.set_value("Banana", 98)

    with patch("pystore_v03.append_record", side_effect = OSError("Logging error")):
        with pytest.raises(OSError):
            db.delete_value("Banana")

    with open(log_filepath, "r", encoding='utf-8') as file:
        log_data = file.readlines()
    
    assert len(log_data) == 1, "The log failed so delete entry should not be in log"

    log_dict = json.loads(log_data[0]) # already established one entry
    assert log_dict["key"] == "Banana"
    assert log_dict["operation"] == "SET"
    assert log_dict["value"] == 98

    assert db.get_value("Banana") == 98, "This should not have been deleted"
    

def test_delete_key_with_none_value(tmp_path):
    log_filepath = tmp_path / "log.json"
    db = PyStore(log_filepath)  
    db.set_value("Banana", None)
    db.delete_value("Banana")

    with open(log_filepath, "r", encoding='utf-8') as file:
        log_file_list = file.readlines()

    assert len(log_file_list) == 2, "2 entries, one set and one delete"

    log_one_dict = json.loads(log_file_list[0])
    assert log_one_dict["key"] == "Banana"
    assert log_one_dict["operation"] == "SET"
    assert log_one_dict["value"] is None

    log_two_dict = json.loads(log_file_list[1])

    assert log_two_dict["key"] == "Banana"
    assert log_two_dict["operation"] == "DELETE"

    with pytest.raises(KeyError):
        db.get_value("Banana")


def test_recover_from_log(tmp_path):
    log_1_path = tmp_path / "log1.json"

    db1 = PyStore(log_filename = log_1_path)
    db1.set_value("Alice", 95)
    db1.set_value("Bob", 88)

    db2 = PyStore(log_filename = log_1_path)
    db2.recover()

    assert db2.get_value("Alice") == 95
    assert db2.get_value("Bob") == 88


def test_recover_updates_and_deletes(tmp_path):
    log_1_path = tmp_path / "log1.json"

    db1 = PyStore(log_filename = log_1_path)
    db1.set_value("Alice", 95)
    db1.set_value("Bob", 88)
    db1.set_value("Alice", 23)
    db1.delete_value("Bob")   

    db2 = PyStore(log_filename = log_1_path)
    db2.recover()

    assert db2.get_value("Alice") == 23

    with pytest.raises(KeyError):
        db2.get_value("Bob")


def test_recover_replaces_existing_state(tmp_path):
    log_1_path = tmp_path / "log1.json"

    db1 = PyStore(log_filename = log_1_path)
    db1.set_value("Alice", 95)
    db1.set_value("Bob", 88)
    db1.set_value("Alice", 23) 

    db2 = PyStore(log_filename = log_1_path)
    db2._database.set_value("Cake", 72) #using the hashtable method to bypass the the logging from the pystore method
    db2.recover()

    assert db2._database._size == 2, "Database should load in the log, not add the log to the previous value so cake should get overridden and only 2 key value pairs expected"
    assert db2.get_value("Bob") == 88
    assert db2.get_value("Alice") == 23

    with pytest.raises(KeyError):
        db2.get_value("Cake")


def test_failed_recovery_preserves_existing_state(tmp_path):
    log_1_path = tmp_path / "log1.json"

    db1 = PyStore(log_filename = log_1_path)
    db1.set_value("Bob", 88)
    db1.set_value("Alice", 23) 

    with open(log_1_path, "a", encoding='utf-8') as file: # if we used w it would truncate whole file
        file.write("This is not JSON lol")


    db2 = PyStore(log_filename = log_1_path)
    db2._database.set_value("Cake", 12) # insert directily into hashtable

    with pytest.raises(json.JSONDecodeError): # JSON file is not in proper format
        db2.recover()
    
    assert db2.get_value("Cake") == 12, "Failed recover should not affect existing state"

    with pytest.raises(KeyError):
        db2.get_value("Bob")

    with pytest.raises(KeyError):
        db2.get_value("Alice")



def test_recover_rejects_invalid_record_and_preserves_state(tmp_path):
    log_1_path = tmp_path / "log1.json"

    db1 = PyStore(log_filename = log_1_path)
    db1.set_value("Alice", 95)
    
    invalid_record_to_write = {"operation": "SET", "key": "Bob", "value": True}
    with open(log_1_path, "a", encoding='utf-8') as file:
        file.write(json.dumps(invalid_record_to_write))
    
    db2 = PyStore(log_filename = log_1_path)
    db2._database.set_value("Cake", 72)

    with pytest.raises(TypeError):
        db2.recover()
    
    assert db2.get_value('Cake') == 72
    
    with pytest.raises(KeyError):
        db2.get_value("Alice")

    with pytest.raises(KeyError):
        db2.get_value("Bob")



def test_normal_database_is_writable():
    db = PyStore()
    db.set_value("Cake", 12)
    db.set_value("Apple", 13)

    db.delete_value("Apple")

    assert db.get_value("Cake") == 12
    with pytest.raises(KeyError):
        db.get_value("Apple")


def test_read_only_blocks_set():
    db = PyStore()
    db._read_only = True

    with pytest.raises(RuntimeError):
        db.set_value("Cake", 18)
    
    with pytest.raises(KeyError):
        db.get_value("Cake")

def test_read_only_blocks_delete():
    db = PyStore()
    db.set_value("Cake", 12)
    db._read_only = True

    with pytest.raises(RuntimeError):
        db.delete_value("Cake")

    assert db.get_value("Cake") == 12, "Cake should remain in the database as it was not deleted"


def test_salvage_recovery_complete_log(tmp_path):
    log_file_path = tmp_path / 'log.json'
    db = PyStore(log_file_path) 

    db.set_value("Cake", 98)
    db.set_value("Pan", 12)

    db.recover_salvage()

    assert db.get_value("Cake") == 98
    assert db.get_value("Pan") == 12

    db.set_value("Apple", 23)
    assert db._read_only is False
    assert db.get_value("Apple") == 23  

def test_salvage_recovery_truncated_log(tmp_path):
    log_file_path = tmp_path / 'log.json'
    db = PyStore(log_file_path) 
    db.set_value("Cake", 98)
    db.set_value("Pan", 12)
    broken_record = '{"operation": "SET", "key": "Cake", "value":' 

    with open(log_file_path, 'a', encoding='utf-8') as file:
        file.write(broken_record)
    
    db.recover_salvage()

    assert db.get_value("Cake") == 98
    assert db.get_value("Pan") == 12

    with pytest.raises(RuntimeError):
        db.set_value("Pop", 12)

    with pytest.raises(RuntimeError):
        db.delete_value("Pan")
    
    assert db._read_only is True 


def test_salvage_recovery_failure_preserves_state(tmp_path):
    log_file_path = tmp_path / 'log.json'
    db = PyStore(log_file_path) 
    db.set_value("Cake", 98)
    db.set_value("Pan", 12)
    broken_record = '{"operation": "SET", "key": "Cake", "value":' 

    with open(log_file_path, 'a', encoding='utf-8') as file:
        file.write(broken_record)

    db.set_value("Apple", 13)

    with pytest.raises(JSONDecodeError):
        db.recover_salvage()
    
    assert db._read_only is False, "Failed salvage should not change read only status"
    assert db.get_value("Cake") == 98, "Failed salvage should not change stored data"
    assert db.get_value("Pan") == 12, "Failed salvage should not change stored data"
    assert db.get_value("Apple") == 13, "Failed salvage should not change stored data"




def test_fsync_failure_preserves_memory(tmp_path):
    temp_path = tmp_path / "log.json"
    db = PyStore(temp_path )
    db.set_value("Cake", 95)
    
    with patch('operation_log.os.fsync', side_effect = OSError("Disk synchronisation failed")):
        with pytest.raises(OSError): 
            db.set_value("Cake", 100)   

    assert db.get_value("Cake") == 95, "Simulated OSError so previous value should remain unchanged" 
    # OSError raised so never get to the line where we append the value to our hashtable
    # This causes a problem, we are not sure if the comitt to memeory was successful

    db2 = PyStore(temp_path)
    db2.recover()

    assert db2.get_value("Cake") == 100

    with open(temp_path, 'r', encoding='utf-8') as file:
        logs = file.readlines()

    assert len(logs) == 2, "Both logs were added so this should have 2" 

            







# source .venv/bin/activate
# python3 -m pytest application/test_pystore_v03.py -v
# @pytest.mark.skip(reason="Temprarily disabled during atomic save refactoring")
'''
To run all test files
'''
# python3 -m pytest -v

'''
To run just one test function
'''
# python3 -m pytest test_pystore_v03.py -v 

