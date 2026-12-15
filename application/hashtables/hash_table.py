class HashTable:
    def __init__(self, capacity):
        self.capacity = capacity
        self._size = 0
        table = []
        for i in range (capacity):
            table.append([])
        self._table = table

    def _hash(self, key):
        #Assuming the key is one string
        values_sum = 0
        for character in key:
            values_sum += ord(character)

        bucket_index = values_sum % self.capacity
        return bucket_index

    def _predict_load_factor(self, potential_new_size):
        num_buckets = len(self._table)
        potential_load_factor = float(potential_new_size / num_buckets)
        return potential_load_factor

    def set_value(self, key, value):
        # first identify if this key already exists or not
        bucket_index = self._hash(key)  # We use the capacity gets updated

        _bucket = self._table[bucket_index]
        value_added = False

        for i in range (len(_bucket)):  # If key exists then update the value without chanding the size metric
            if _bucket[i][0] == key:
                _bucket[i] = (key, value)
                value_added = True
                break # break out of the for loop as soon as we find a match after setting value added to true so ski[ next if]

        if value_added == False: # No duplicate found so check if adding a new value would require load factor > threshold
            potential_new_size = self._size + 1
            predicted_load_factor = self._predict_load_factor(potential_new_size)

            if predicted_load_factor > 0.75:
                self._resize()
                bucket_index = self._hash(key)
                _bucket = self._table[bucket_index]
                _bucket.append((key, value)) # Adding new value to end of bucket if no duplicate was found
                self._size += 1 # We can now increase the actual size parameter by 1

            else:
                _bucket.append((key, value)) # Adding new value to end of bucket if no duplicate was found
                self._size += 1


    def get_value(self, key):
        bucket_index = self._hash(key)
        bucket = self._table[bucket_index]
        for pair in bucket:
            if pair[0] == key:
                return pair[1] # This exits the function so nothing else happens after it

        else:
            raise KeyError("This key is not in the bucket")

    def delete_value(self, key):
        bucket_index = self._hash(key)
        bucket = self._table[bucket_index]

        for index, pair in enumerate(bucket):
            if pair[0] == key:
                del bucket[index]
                self._size -= 1
                break

        else:
            raise KeyError("This key does not exist in the bucket")

    def load_factor(self):
        num_buckets = len(self._table)
        load_factor = float(self._size / num_buckets)
        return load_factor


    def _resize(self):
        old_bucket_array = self._table
        num_buckets = len(old_bucket_array)

        new_bucket_array = []

        for i in range (num_buckets * 2):
            new_bucket_array.append([])

        self.capacity = num_buckets * 2

        for bucket in old_bucket_array:
            for pair in bucket:
                key = pair[0]

                new_bucket_index = self._hash(key) #calculating the new bucket index
                new_bucket_array[new_bucket_index].append(pair)


        self._table = new_bucket_array # Means the table has now been resized




hashtable = HashTable(5)
hashtable.set_value("bnanauihaihua", 2)
hashtable.set_value("karp", 21)
hashtable.set_value("alaiud", 213)
hashtable.set_value("bna", 9)
hashtable.set_value("bna", 10)
hashtable.set_value("ban", 10)
hashtable.set_value("bkarm", 10)


hashtable.set_value("bkarm2", 10) # certain keys give an error but other ones don't
hashtable.set_value("bn23a", 10)
hashtable.set_value("bkar3m", 10)
hashtable.set_value("aladldl12a", 10)


hashtable.set_value("banana", 67)
hashtable.set_value("apple", 97)



# source .venv/bin/activate
# python3 -m pytest -v
# python3 hash_table.py