from hash_table import HashTable
import pytest 

def test_HashTable():
    capacity = 5
    hashtable_list = HashTable(capacity)
    assert len(hashtable_list._table) == capacity, "The hash table does ot have an outer list of 5 elements"

def test_bucket_independence():
    capacity = 3
    hashtable_list = HashTable(capacity)._table
    hashtable_list[0].append("Banana") 
    assert len(hashtable_list[1]) == len(hashtable_list[2]) == 0, "The second and thrid bucket are not empty"

def test_basic_hashing():
    capacity = 8
    hash_object = HashTable(capacity)
    bucket_index = hash_object._hash("ABC")
    assert bucket_index == 6, "The bucket index is not as expected"

def test_valid_index():
    capacity = 8
    hash_object = HashTable(capacity)
    bucket_index = hash_object._hash("ABC")
    assert bucket_index < capacity, "The bucket index is not within the capacity range"
    assert 0 <= bucket_index, "The bucket index cannot be negative"

def test_collision():
    capacity = 8
    hash_object = HashTable(capacity)
    bucket_index_1 = hash_object._hash("AB")
    bucket_index_2 = hash_object._hash("BA")

    assert bucket_index_1 == bucket_index_2, "The bucket indicies are not equal as expected"


def test_insert_new_key():
    capacity = 5
    key = "banana"
    value = 67
    hash_object = HashTable(capacity)
    hash_object.set_value(key, value) 
    bucket_index = hash_object._hash(key)

    assert (key, value) in hash_object._table[bucket_index], "The key value pair was not added to the correct bucket"
    assert len(hash_object._table[bucket_index]) == 1, "We added more than one key value pair"
    assert hash_object._size == 1, "The size should not have changed"

def test_updating_existing_key():
    capacity = 5
    key = "banana"
    value1 = 67
    value2 = 98
    hash_object = HashTable(capacity)
    hash_object.set_value(key, value1) 
    hash_object.set_value(key, value2) 

    bucket_index = hash_object._hash(key)

    assert (key, value2) in hash_object._table[bucket_index], "Did not save value 2 as expected"
    assert (key, value1) not in hash_object._table[bucket_index], "Accidentally saved value 1"
    assert len(hash_object._table[bucket_index]) == 1, "Have more than 1 key-value pair saved in this bucket"

def test_collision_handling():
    capacity = 5
    hash_object = HashTable(capacity)
    hash_object.set_value("AB", 90)
    hash_object.set_value("BA", 75)

    bucket_index_1 = hash_object._hash("AB")
    bucket_index_2 = hash_object._hash("BA")

    assert bucket_index_1 == bucket_index_2, "The pairs were put in separate buckets"
    colliding_index = bucket_index_1

    assert ("AB", 90) in hash_object._table[colliding_index], "This pair is not in the correct bucket"
    assert ("BA", 75) in hash_object._table[colliding_index], "This pair is not in the correct bucket"
    
    hash_object.set_value("BA", 80)
    assert ("BA", 80) in hash_object._table[colliding_index], "Did not save correct value after change as expected"
    assert ("AB", 90) in hash_object._table[colliding_index], "Did not save correct value after change as expected"
    assert len(hash_object._table[colliding_index]) == 2, "We do not have 2 values"

def test_retrieve_existing_key():
    capacity = 5
    hash_object = HashTable(capacity)
    key = "AB"
    value = 90
    hash_object.set_value(key, value)
    retrieved_value = hash_object.get_value(key)

    assert retrieved_value == value, "We did not retrieve the correct value"
    
def test_retrieve_missing_key():
    capacity = 5
    hash_object = HashTable(capacity)
    with pytest.raises(KeyError):
        hash_object.get_value("Goku")

def test_retrive_colliding_keys():
    capacity = 5
    hash_object = HashTable(capacity)
    hash_object.set_value("AB", 90)
    hash_object.set_value("BA", 75)

    value1 = hash_object.get_value("AB")
    value2 = hash_object.get_value("BA")

    assert value1 == 90, "The valye is incorrect"
    assert value2 == 75, "The value is incorrect"

def test_retrive_None():
    capacity = 5
    hash_object = HashTable(capacity)
    hash_object.set_value("Logan", None)
    assert hash_object.get_value("Logan") is None, "We did not retrieve a value of None as expected"

def test_missing_key_in_occupied_bucket():
    capacity = 5
    hash_object = HashTable(capacity)
    hash_object.set_value("AB", None)
    
    with pytest.raises(KeyError):
        hash_object.get_value("BA")

def test_delete_existing_key():
    capacity = 5
    hash_object = HashTable(capacity)
    hash_object.set_value("AB", None)
    hash_object.delete_value("AB")
    
    with pytest.raises(KeyError):
        hash_object.get_value("AB")

def test_delete_missing_key():    
    capacity = 5
    hash_object = HashTable(capacity)
    with pytest.raises(KeyError):
        hash_object.delete_value("AB")

def test_delete_colliding_key():  
    capacity = 5
    hash_object = HashTable(capacity)
    hash_object.set_value("AB", None)
    hash_object.set_value("BA", 67)

    hash_object.delete_value("BA")

    with pytest.raises(KeyError):
        hash_object.get_value("BA")
    
    assert hash_object.get_value("AB") is None, "Did not retrive the correct value in the colliding key test"

def test_delete_and_reinsert():
    capacity = 5
    hash_object = HashTable(capacity)
    hash_object.set_value("AB", None)
    hash_object.delete_value("AB")
    hash_object.set_value("AB", 67)

    assert hash_object.get_value("AB") == 67, "We got an incorrect value"

def test_initial_size():
    capacity = 5
    hash_object = HashTable(capacity)
    assert hash_object._size == 0, "The initial size parameter is non zero"

def test_size_after_insertion():
    capacity = 5
    hash_object = HashTable(capacity)

    hash_object.set_value("banana", 80)
    hash_object.set_value("apple", 90)
    hash_object.set_value("Kiwi", 18)

    assert hash_object._size == 3, "The size is incorrect, it should be three"

def test_size_after_update():
    capacity = 5
    hash_object = HashTable(capacity)
    hash_object.set_value("banana", 80)
    hash_object.set_value("banana", 90)
    assert hash_object._size == 1, "The size is incorrect, it should be 1"

def test_size_after_deletion():
    capacity = 5
    hash_object = HashTable(capacity)
    hash_object.set_value("banana", 80)
    hash_object.set_value("apple", 90)
    hash_object.delete_value("apple")

    assert hash_object._size == 1, "The size is incorrect, it should be 1 after we deleted a key"

def test_size_after_with_error():
    capacity = 5
    hash_object = HashTable(capacity)
    hash_object.set_value("banana", 80)
    with pytest.raises(KeyError):
        hash_object.delete_value("apple")

    assert len(hash_object._table[hash_object._hash("banana")]) == 1, "Confirming that the table did not change after a failed deletion"

def test_empty_load_factor():
    capacity = 5
    hash_object = HashTable(capacity)
    load_factor = hash_object.load_factor()
    assert load_factor == 0, "The load factor is not 0 like was expected"

def test_partial_load_factor():
    capacity = 5
    hash_object = HashTable(capacity)
    hash_object.set_value("banana", 80)
    hash_object.set_value("apple", 90)
    hash_object.set_value("cake", 80)
    load_factor = hash_object.load_factor()
    assert load_factor == 0.6, "The load factor is not 0.6 like was expected"

def test_load_factor_after_deletion():
    capacity = 5
    hash_object = HashTable(capacity)
    hash_object.set_value("banana", 80)
    hash_object.set_value("apple", 90)
    hash_object.set_value("cake", 80)
    hash_object.delete_value("cake")
    load_factor = hash_object.load_factor()
    assert load_factor == 0.4, "The load factor is not 0.4 like was expected"

def test_resize_capacity():
    capacity = 4
    hash_object = HashTable(capacity)    
    hash_object._resize()

    assert len(hash_object._table) == capacity * 2

def test_resize_preserves_values():
    capacity = 4
    hash_object = HashTable(capacity)    
    hash_object.set_value("banana", 80)
    hash_object.set_value("apple", 90)
    hash_object.set_value("AB", 80)

    hash_object._resize() 
    assert hash_object.get_value("AB") == 80, "The value changes after rehashing, this should not happen"
    assert hash_object.get_value("banana") == 80, "The value changes after rehashing, this should not happen"
    assert hash_object.get_value("apple") == 90, "The value changes after rehashing, this should not happen"

def test_resize_preserves_size():
    capacity = 4
    hash_object = HashTable(capacity) 
    hash_object.set_value("banana", 80)
    hash_object.set_value("apple", 90)
    hash_object.set_value("cake", 80)   

    before_size = hash_object._size

    hash_object._resize() 
    new_size = hash_object._size

    assert new_size == before_size, "The size should be invariant"

def test_collisions_surviving_resizing():
    capacity = 4
    hash_object = HashTable(capacity) 
    hash_object.set_value("AB", 80)
    hash_object.set_value("BA", 90)

    hash_object._resize()

    assert hash_object.get_value("AB") == 80, "The value was changed after the resize"
    assert hash_object.get_value("BA") == 90, "The value was changed after the resize"

def test_no_resize_at_threshold():
    capacity = 4
    hash_object = HashTable(capacity)     
    hash_object.set_value("AB", 80)
    hash_object.set_value("BA", 90)
    hash_object.set_value("BAH", 99)
    assert capacity == len(hash_object._table), "no resizing happened yet"

def test_automatic_resize():
    capacity = 4
    hash_object = HashTable(capacity)
    hash_object.set_value("AB", 80)
    hash_object.set_value("BA", 90)
    hash_object.set_value("BAH", 99)       
    hash_object.set_value("BAHlai", 99)    
    assert hash_object.capacity == 2 * capacity, "Resizing should have occured and the capacity should have doubled"

def test_update_does_not_resize():
    capacity = 4
    hash_object = HashTable(capacity)
    hash_object.set_value("AB", 80)
    hash_object.set_value("BA", 90)
    hash_object.set_value("BAH", 99)   
    hash_object.set_value("AB", 45)   

    assert hash_object.capacity == capacity, "An element was updated so this should not have been resized"

def test_values_survive_auto_resize():
    capacity = 4
    hash_object = HashTable(capacity)
    hash_object.set_value("AB", 80)
    hash_object.set_value("BA", 90)
    hash_object.set_value("BAH", 99)   
    hash_object.set_value("BliA", 902)
    hash_object.set_value("RiceH", 999)    
    hash_object.set_value("D", 946)    

    assert hash_object.get_value("BAH") == 99, "After resizing we can no longer obtain the value for the key BAH"   
    assert hash_object.get_value("AB") == 80, "After resizing we can no longer obtain the value for the key AB"   
    assert hash_object.get_value("BA") == 90, "After resizing we can no longer obtain the value for the key BAH"   
    assert hash_object.get_value("BliA") == 902, "After resizing we can no longer obtain the value for the key BliA"   
    assert hash_object.get_value("RiceH") == 999, "After resizing we can no longer obtain the value for the key RiceH"      
    assert hash_object.get_value("D") == 946, "After resizing we can no longer obtain the value for the key D"    

def test_repeated_resizing():
    capacity = 4
    hash_object = HashTable(capacity)

    for i in range (13):
        key = "student " + str(i)
        value = i * 10
        hash_object.set_value(key, value)

    assert hash_object._size == 13, "The size should be 13"
    assert hash_object.capacity == 32, "The capacity should now be 32"

# source .venv/bin/activate
# python3 -m pytest -v