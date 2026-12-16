import pytest
from pystore_v03 import PyStore
from cli import main
from unittest.mock import patch


def test_cli_exit(monkeypatch, capsys):
    '''
    Tests what happens when we put exit into the command line interface
    '''
    commands = iter(['EXIT'])

    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: next(commands) # we use print(input('pystore> ')) The string is passed as the prompt
    )

    main() 
    printed_output = capsys.readouterr()
    assert "Goodbye!" in printed_output.out
    assert "Welcome to PyStore!" in printed_output.out

    
'''
SET Cake int 95
GET Cake
DELETE Cake
GET Cake
EXIT
'''

def test_cli_set_get_delete(monkeypatch, capsys, tmp_path):

    temp_log_path = tmp_path / "log.json" # temporary file so we don't save to the development log

    commands = iter(['SET Cake int 95', 'GET Cake', 'DELETE Cake', 'GET Cake', 'EXIT'])

    monkeypatch.setattr(
        'builtins.input',
        lambda prompt : next(commands)
    )

    with patch("cli.PyStore", return_value = (PyStore(temp_log_path))):
        main()

    printed_output = capsys.readouterr()

    assert "Welcome to PyStore!" in printed_output.out
    assert "95" in printed_output.out
    assert "Error: Key Cake is not found" in printed_output.out
    assert "Goodbye!" in printed_output.out


def test_cli_save_load(monkeypatch, capsys, tmp_path):
    
    temp_log_path = tmp_path / "log.json"
    temp_snapshot_path = tmp_path / "snapshot.json"

    commands = iter(['SET Cake int 95', f'SAVE {temp_snapshot_path}', 'SET Cake int 100', f'LOAD {temp_snapshot_path}', 'GET Cake', 'EXIT'])

    monkeypatch.setattr(
        'builtins.input',
        lambda prompt: next(commands)
    )

    with patch('cli.PyStore', return_value = PyStore(temp_log_path)):
        main()
    
    printed_output = capsys.readouterr().out.split('\n') # take the out data and split it at the new lines to make a list

    assert "Welcome to PyStore!" in printed_output
    assert "Goodbye!" in printed_output
    assert "95" in printed_output, "snapshot containing cake with value of 95 was loaded"
    assert "Database saved" in printed_output
    assert "Database loaded" in printed_output 
    
    assert temp_snapshot_path.exists(), 'Snapshot file should exist'


def test_cli_recovery(monkeypatch, capsys, tmp_path):

    temp_log_path = tmp_path / "log.json"
    commands_log_1 = iter(['SET Cake int 95', 'SET Apple str Red', 'EXIT'])
    commands_log_2 = iter(['RECOVER', 'GET Cake', 'GET Apple', 'EXIT'])

    with patch('cli.PyStore', return_value = PyStore(temp_log_path)):
        # two patch blocks means we get two pystore instances initialised 

        monkeypatch.setattr(
            'builtins.input',
            lambda prompt: next(commands_log_1)
        )

        main() 
    
    with patch('cli.PyStore', return_value = PyStore(temp_log_path)):

        monkeypatch.setattr(
            'builtins.input',
            lambda prompt: next(commands_log_2)
        )

        main()

    cli_print_log = capsys.readouterr().out.split('\n')

    assert "95" in cli_print_log, "Value was recovered from the log file"
    assert 'Red' in cli_print_log, "Value was recovered from the log file"
    assert "Database recovered" in cli_print_log


def test_cli_invalid_commands(monkeypatch, capsys, tmp_path):

    temp_log_path = tmp_path / 'log.json'
    commands = iter(['SET Cake int abc', 'GET', 'DELETE Missing', 'SAVE', 'HELLO', 'EXIT'])

    with patch ('cli.PyStore', return_value= PyStore(temp_log_path)):

        monkeypatch.setattr(
            'builtins.input',
            lambda prompt: next(commands)
        )

        main()
    
    cli_print_log = capsys.readouterr().out.split('\n')

    assert 'Goodbye!' in cli_print_log
    assert 'Unknown command' in cli_print_log
    assert 'SAVE requires a command in the format SAVE file.json' in cli_print_log
    assert "Error: 'This key is not in the bucket'" in cli_print_log
    assert 'GET requires a key, no value required: Expect GET KEY' in cli_print_log
    assert "Error: invalid literal for int() with base 10: 'abc'" in cli_print_log



def test_cli_failed_load_preserves_data(monkeypatch, capsys, tmp_path):

    temp_log_path = tmp_path / 'log.json'
    
    commands = iter(['SET Cake int 95', 'LOAD missing.json', 'GET Cake', 'EXIT'])

    monkeypatch.setattr(
        'builtins.input',
        lambda prompt: next(commands)
    )

    with patch('cli.PyStore', return_value = PyStore(temp_log_path)):
        main()

    cli_print_log = capsys.readouterr().out.split('\n')

    assert any('No such file or directory' in line for line in cli_print_log)
    assert '95' in cli_print_log
    assert 'Goodbye!' in cli_print_log




# source .venv/bin/activate
# python3 -m pytest application/test_cli.py -v

    