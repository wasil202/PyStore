from pystore_v03 import PyStore
db = PyStore() # initialise outside loop so each command operates on same instance

def parse_value(value_type, raw_value):
    normalised_value_type = value_type.lower()

    if normalised_value_type == 'int':
        return int(raw_value)
    
    elif normalised_value_type == 'float':
        return float(raw_value)
    
    elif normalised_value_type == 'str':
        return raw_value # already a string
    
    elif normalised_value_type == 'none':
        if raw_value != "":
            raise ValueError("None does not accept a value")
        return None
    
    else:
        raise ValueError('Unsupported value type')




print("Welcome to PyStore!")

user_input = "" 

while True:
    user_input = input("pystore> ").strip()

    if user_input != "":
        split_user_input_list = user_input.split()
        command = split_user_input_list[0].upper()

        if command == "EXIT" and len(split_user_input_list) == 1:
            break # closes the CLI
        
        if command in ("GET", 'SET', 'DELETE'):
            if command == 'SET':
            # Accept SET KEY TYPE VALUE
            # Also accept SET KEY none
                
                try:
                    if len(split_user_input_list) == 4:
                        key = split_user_input_list[1]
                        value_type = split_user_input_list[2]
                        raw_value = split_user_input_list[3]
                        value = parse_value(value_type, raw_value)
                        db.set_value(key, value)
                        print("OK")

                    elif len(split_user_input_list) == 3:
                        key = split_user_input_list[1]
                        raw_value = split_user_input_list[2]

                        if raw_value.upper() is not "NONE":
                            raise ValueError("A value and type are required, SET KEY TYPE VALUE. ")

                        value = parse_value(raw_value, "")

                        db.set_value(key, value)
                        print("OK")

                    else:
                        print("SET requires a Key and a Value: Expect SET KEY TYPE VALUE for None values do not provide a type")

                except (ValueError, KeyError) as error:
                    print(f"Error: {error}")


            elif command == 'GET':
                if len(split_user_input_list) != 2:
                    print('GET requires a key, no value required: Expect GET KEY')
                else:
                    print(f"Recognised {command} command")
                    key = split_user_input_list[1]

            
            elif command == "DELETE":
                if len(split_user_input_list) != 2:
                    print('DELETE reuires a key, no value required: Expect DELETE KEY')
                else:
                    print(f"Recognised {command} command")
                    key = split_user_input_list[1]
            
        else:
            if command == 'EXIT':
                print("To Exit just enter Exit with no other text")
            else:
                print("Unknown command")

    else:
        print("Enter a command")

print("Goodbye!") 



'''
source .venv/bin/activate
cd application
python3 cli.py
'''