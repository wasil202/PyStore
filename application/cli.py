from pystore_v03 import PyStore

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



def main():
    db = PyStore('pystore_log.json') # initialise outside loop so each command operates on same instance

    print("Welcome to PyStore!")

    user_input = "" 

    while True:
        user_input = input("pystore> ").strip()

        if user_input != "":
            split_user_input_list = user_input.split()
            command = split_user_input_list[0].upper()

            if command == "EXIT" and len(split_user_input_list) == 1:
                break # closes the CLI
            
            if command in ("GET", 'SET', 'DELETE', 'SAVE', 'LOAD', 'RECOVER'):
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

                            if raw_value.upper() != "NONE":
                                raise ValueError("A value and type are required, SET KEY TYPE VALUE. ")

                            value = parse_value(raw_value, "")

                            db.set_value(key, value)
                            print("OK")

                        else:
                            print("SET requires a Key and a Value: Expect SET KEY TYPE VALUE for None values do not provide a type")

                    except (ValueError, KeyError) as error:
                        print(f"Error: {error}")


                elif command == 'GET':
                    
                    try:
                        if len(split_user_input_list) != 2:
                            print('GET requires a key, no value required: Expect GET KEY')
                        else:
                            # print(f"Recognised {command} command")
                            key = split_user_input_list[1]
                            retrived_value = db.get_value(key)
                            print(f"{retrived_value}")
                    except (KeyError) as error:
                        print(f"Error: Key {key} is not found") 


                elif command == "DELETE":

                    try:
                        if len(split_user_input_list) != 2:
                            print('DELETE requires a key, no value required: Expect DELETE KEY')
                        else:
                            print(f"Recognised {command} command")
                            key = split_user_input_list[1]
                            db.delete_value(key)
                            print("OK")
                    except(KeyError, ValueError) as error:
                        print(f"Error: {error}")
                
                elif command == "SAVE":

                    try:
                        if len(split_user_input_list) != 2:
                            print('SAVE requires a command in the format SAVE file.json ') # already found command so it must be the only entry
                        else:
                            filename = split_user_input_list[1]
                            if filename.endswith('.json'):

                                db.save(filename)
                                print('Database saved')
                            else:
                                raise ValueError("The save file must be a json")
                        
                    except (OSError, ValueError) as error:
                        print(f"Error: {error}")
                
                elif command == 'LOAD':

                    try:
                        if len(split_user_input_list) != 2:
                            print('LOAD requires the format LOAD file.json')
                        else:
                            filename = split_user_input_list[1]
                            if filename.endswith('.json'):
                                db.load(filename)
                                print("Database loaded")
                            else:
                                raise ValueError("The filename must be a json")
                    
                    except(OSError, ValueError) as error:
                        print(f"Error: {error}")

                elif command == 'RECOVER': # reconstructs the database from logs, different from loading the snapshot.
                    
                    try:
                        if len(split_user_input_list) != 1:
                            print('Recovery only requires the command RECOVER')
                        else:
                            db.recover()
                            print("Database recovered")
                    
                    except(OSError, ValueError, TypeError) as error:
                        print(f"Error: {error}")

            else:
                if command == 'EXIT':
                    print("To Exit just enter Exit with no other text")
                else:
                    print("Unknown command")

        else:
            print("Enter a command")

    print("Goodbye!") 


if __name__ == '__main__':
    main()

'''
source .venv/bin/activate
cd application
python3 cli.py
'''