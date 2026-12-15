from operation_log import create_set_record, append_record, create_delete_record, apply_record, replay_log, validate_record, has_incomplete_final_line, get_final_line, replay_valid_prefix
import pytest
import json 
from json import JSONDecodeError
from pathlib import Path




def test_create_set_record():
    message_dictionary = create_set_record("apple", 80)
    assert message_dictionary["key"] == "apple"
    assert message_dictionary["value"] == 80
    assert message_dictionary["operation"] == "SET"

def test_create_set_record_with_none():
    message_dictionary = create_set_record("apple", None)
    assert message_dictionary["key"] == "apple"
    assert message_dictionary["value"] is None
    assert message_dictionary["operation"] == "SET"
      
def test_create_set_record_returns_new_dictionary():
    message_dictionary = create_set_record("apple", 80)

    log_text = message_dictionary["operation"] + " " + message_dictionary["key"] + " " + str(message_dictionary["value"])

    assert message_dictionary["key"] == "apple"
    assert message_dictionary["value"] == 80
    assert message_dictionary["operation"] == "SET"



def test_append_creates_file(tmp_path):
    filename = tmp_path / "log.json"
    message_dictionary = create_set_record("apple", 80)
    append_record(filename, message_dictionary)

    assert filename.exists(), "Tells us the file exists after we append a record"



def test_append_preserves_existing_records(tmp_path):
    filename = tmp_path / "log.json"
    message_dictionary = create_set_record("apple", 80)
    append_record(filename, message_dictionary)

    message2_dictionary = create_set_record("banana", 92)
    append_record(filename, message2_dictionary)

    with open(filename, "r", encoding='utf-8') as file:
        log_list = file.readlines() 

    # assert log_list[0] == '{"operation": "SET", "key": "apple", "value": 80}\n'
    # assert log_list[1] == '{"operation": "SET", "key": "banana", "value": 92}\n'

    assert json.loads(log_list[0]) == message_dictionary, "Prefer this to direct key checks as dont want a failure due to white space etc"
    assert json.loads(log_list[1]) == message2_dictionary


    message3_dictionary = create_set_record("Orange", 2)
    append_record(filename, message3_dictionary)

    with open(filename, "r", encoding='utf-8') as file:
        log_list = file.readlines()
    
    # assert log_list[0] == '{"operation": "SET", "key": "apple", "value": 80}\n'
    # assert log_list[1] == '{"operation": "SET", "key": "banana", "value": 92}\n' # the string will contain the trailing new line character
    # assert log_list[2] == '{"operation": "SET", "key": "Orange", "value": 2}\n' # note \n is at end outside dictionary as we start new line there

    assert json.loads(log_list[0]) == message_dictionary, "Prefer this to direct key checks as dont want a failure due to white space etc"
    assert json.loads(log_list[1]) == message2_dictionary
    assert json.loads(log_list[2]) == message3_dictionary



def test_append_valid_json_lines(tmp_path):
    filename = tmp_path / "log.json"
    message_dictionary = create_set_record("cabage", 43)
    message2_dictionary = create_set_record("cake", 12)

    append_record(filename, message_dictionary)
    append_record(filename, message2_dictionary)

    with open(filename, "r", encoding='utf-8') as file:
        log_list = file.readlines()
    
    for entry in log_list:
        assert type(json.loads(entry)) == dict, 'We extract a dictionary as required'


def test_create_delete_record():
    key = "Alice"

    message_dict = create_delete_record(key)
    assert message_dict['operation'] == 'DELETE'
    assert message_dict['key'] == "Alice"

def test_delete_record_has_no_value():
    key = "Alice"

    message_dict = create_delete_record(key)
    
    with pytest.raises(KeyError):
        message_dict["value"]


def test_append_mixed_records(tmp_path):
    filename = tmp_path / "log.json"
    set_message_dict = create_set_record("Alice", 90)
    append_record(filename, set_message_dict)

    set_message_dict2 = create_set_record("Coco", 61)
    append_record(filename, set_message_dict2)

    delete_message_dict = create_delete_record("Coco")
    append_record(filename, delete_message_dict)

    with open(filename, "r", encoding='utf-8') as file:
        lines_list = file.readlines()
    
    assert json.loads(lines_list[0]) == set_message_dict
    assert json.loads(lines_list[1]) == set_message_dict2
    assert json.loads(lines_list[2]) == delete_message_dict


def test_apply_set_record():
    dictionary = {}
    key="Alice"
    value=90
    record_dic =  create_set_record(key, value)
    apply_record(dictionary, record_dic)

    assert dictionary["Alice"] == 90

def test_apply_set_updates_existing_key():
    dictionary = {"Alice" : 67}
    key="Alice"
    value=90
    record_dic =  create_set_record(key, value)
    apply_record(dictionary, record_dic)

    assert dictionary["Alice"] == 90

def test_apply_delete_record():
    dictionary = {"Alice" : 67}
    key="Alice"
    record_dic =  create_delete_record(key)
    apply_record(dictionary, record_dic)
    
    with pytest.raises(KeyError):
        dictionary["Alice"]

def test_apply_delete_missing_key():
    dictionary = {"Alice" : 67}
    key="Alice"
    record_dic =  create_delete_record(key)
    apply_record(dictionary, record_dic)
    
    record_dic =  create_delete_record(key)
    apply_record(dictionary, record_dic)

    assert dictionary == {}


def test_replay_single_set(tmp_path):
    key = "Alice"
    value = 67
    temp_path = tmp_path / "log.json"

    with open(temp_path, "w", encoding='utf-8') as file:
        record_dic = create_set_record(key, value)
        file.write(json.dumps(record_dic))

    recovered_dictionary = replay_log(temp_path)
    
    assert recovered_dictionary["Alice"] == 67
    assert len(recovered_dictionary) == 1


def test_replay_multiple_sets(tmp_path):
    temp_path = tmp_path / "log.json"

    append_record(temp_path, create_set_record("Alice", 67))
    append_record(temp_path, create_set_record("Bob", 92))
    append_record(temp_path, create_set_record("Cake", None))

    recovered_log_dictionary = replay_log(temp_path)

    assert recovered_log_dictionary["Alice"] == 67
    assert recovered_log_dictionary["Bob"] == 92
    assert recovered_log_dictionary["Cake"] is None 

def test_replay_updates_and_deletes(tmp_path):
    temp_path = tmp_path / "log.json"

    append_record(temp_path, create_set_record("Alice", 67))
    append_record(temp_path, create_set_record("Alice", 89))
    append_record(temp_path, create_set_record("Bob", 109))    
    append_record(temp_path, create_delete_record("Bob"))
    append_record(temp_path, create_set_record("Tyler", 11)) 

    recovered_log_dictionary = replay_log(temp_path)    

    assert recovered_log_dictionary["Alice"] == 89
    with pytest.raises(KeyError):
        recovered_log_dictionary["Bob"] 
    
    assert recovered_log_dictionary["Tyler"] == 11


def test_replay_empty_log(tmp_path):
    temp_path = tmp_path / "log.json"
    temp_path.touch()
    
    # with open(temp_path, "w", encoding='utf-8') as file:
    #     pass

    recovered_log_dictionary = replay_log(temp_path) # replay log will deserialise it 
    assert recovered_log_dictionary == {} 


def test_validate_valid_records():
    validate_record(create_set_record("Alice", 98))
    validate_record(create_delete_record("Alice"))    

def test_validate_rejects_bool():
    record = create_set_record("Alice", True)
    with pytest.raises(TypeError):
        validate_record(record)
        # validate_record(create_set_record("Alice", True))    

def test_validate_unknown_operation():
    with pytest.raises(ValueError):
        validate_record({"operation": "Apple", "key": "Alice", "value": 95})

def test_validate_missing_fields():
    with pytest.raises(ValueError):
        validate_record({"operation": "SET", "value": 95})

def test_validate_rejects_non_string_key():
    with pytest.raises(TypeError):
        validate_record({"operation": "SET", "key": 123, "value": 95})

def test_validate_rejects_extra_delete_field():
    with pytest.raises(ValueError):
        validate_record({"operation": "DELETE", "key": "Nice", "value": None})

def test_validate_rejects_non_dictionary():
    with pytest.raises(TypeError):
        validate_record(["operation", "DELETE", "key", "Nice", "value", 89])


def test_detect_complete_log(tmp_path):
    temp_path = tmp_path / "log.json"
    append_record(temp_path, create_set_record("Apple", 98))
    append_record(temp_path, create_set_record("Cake", 28))
    assert has_incomplete_final_line(temp_path) == False, "The file is complete so this should be false"

def test_detect_incomplete_final_line(tmp_path):
    temp_path = tmp_path / "log.json"
    append_record(temp_path, create_set_record("Apple", 98))
    append_record(temp_path, create_set_record("Cake", 28))

    broken_json = '{"operation": "SET", "key": "Banana", "value":'

    with open(temp_path, "a", encoding='utf-8') as file:
        file.write(broken_json) # add some broken json without \n manual;l

    assert has_incomplete_final_line(temp_path) == True, "This is is incomplete so should have returned"

def test_detect_empty_log(tmp_path):
    temp_path = tmp_path / "log.json"
    temp_path.touch()

    assert has_incomplete_final_line(temp_path) == False


def test_detect_valid_json_without_newline(tmp_path):
    temp_path = tmp_path / "log.json"
    append_record(temp_path, create_set_record("Ham and Cheese", 23))
    append_record(temp_path, create_set_record("Cake", 13))

    with open(temp_path, "r", encoding='utf-8') as file:
        text = file.read()
    
    text = text[:-1] # removed the \n at the end of the final line, this counts as one character

    with open(temp_path, "w", encoding='utf-8') as file:
        file.write(text) # putting this back into the same file, overwritting current content

    with open(temp_path, "r", encoding='utf-8') as file:
        text_no_new_line = file.read() 
    
    # print(repr(text_no_new_line))
    # print("")
    # print(text_no_new_line)

    assert has_incomplete_final_line(temp_path) is False 
    

def test_get_final_line(tmp_path):
    temp_path = tmp_path / "log.json"
    append_record(temp_path, create_set_record("Ham and Cheese", 23))
    append_record(temp_path, create_set_record("Cake", 13))
    expected = json.dumps({"operation": "SET", "key": "Cake", "value": 13}) # convert this into string

    assert get_final_line(temp_path)[:-1] == expected # removed the new line character


def test_get_final_line_empty(tmp_path):
    temp_path = tmp_path / "log.json"     
    temp_path.touch() # make empty fiile
    assert  get_final_line(temp_path) == ""



def test_salvage_valid_log(tmp_path):
    temp_path = tmp_path / 'log.json'

    record1 = create_set_record("Apple", 987)
    record2 = create_set_record("Orange", 97)

    append_record(temp_path, record1)
    append_record(temp_path, record2)

    recreated_dict, did_final_line_fail = replay_valid_prefix(temp_path)
    print(recreated_dict)
    print(type(recreated_dict))

    assert recreated_dict == {
        "Apple": 987,
        "Orange": 97
    }

    assert did_final_line_fail is False, "Final line passed"



def test_salvage_truncated_final_record(tmp_path):
    temp_path = tmp_path / 'log.json'

    append_record(temp_path, create_set_record("Apple", 987))
    append_record(temp_path, create_set_record("Cake", 12))

    incomplete_json = '{"key": 98, "value", } '
    with open(temp_path, "a", encoding='utf-8') as file:
        file.write(incomplete_json)

    salvaged_data_dictionary, final_line_broken = replay_valid_prefix(temp_path)

    assert final_line_broken is True

    assert salvaged_data_dictionary == {
        "Apple": 987,
        "Cake": 12
    }


def test_salvage_corrupted_middle_record(tmp_path):
    temp_path = tmp_path / 'log.json'

    append_record(temp_path, create_set_record("Cake", 23))
    incomplete_json = '{"Apple":98, "Orange"}'
    
    with open(temp_path, 'a', encoding='utf-8') as file:
        file.write(incomplete_json)
    
    append_record(temp_path, create_set_record("Banana", 2))

    with pytest.raises(JSONDecodeError):
        replay_valid_prefix(temp_path)


def test_salvage_invalid_final_record(tmp_path):
    temp_path = tmp_path / 'log.json'   
    append_record(temp_path, create_set_record("Cake", 23))
    append_record(temp_path, create_set_record("Cake", False))


    with pytest.raises(TypeError):
        replay_valid_prefix(temp_path)






    








# python3 -m pytest application/test_operation_log.py -v -s 