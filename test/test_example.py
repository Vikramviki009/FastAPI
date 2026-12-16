def test_equal_or_not_equal():
    num_list=[1,3,4,5,5]
    validated = True
    bool_list = [False, 0]
    assert all(num_list)
    assert not any(bool_list)
    assert isinstance(validated, bool)

import pytest

def test_is_instance():
    assert isinstance("this is string", str)
    assert not isinstance("5", int)

def test_boolean_check():
    validated = False
    # assert validated is True
    assert validated is not True
    assert validated is False

def test_type():
    assert type("str") is str
    assert type(5) is int

def test_greater_than_or_lesser_than():
    assert 5 >4
    assert 5 < 6

def test_list():
    num_list = [1,2,3,4,5,6,7,8,9, 10]
    any_list=[False, False]
    assert 1 in num_list
    assert False in any_list
    assert 0 in any_list
    assert all(num_list) # simillar to every method of javascript
    assert not any(any_list)# simillar to some method in javascript
    assert issubclass(bool, int)
    assert (True + True +True) == 3

class Student():
    def __init__(self, first_name: str, last_name: str, major: str, years: int):
        self.first_name = first_name
        self.last_name = last_name
        self.major = major
        self.years = years

@pytest.fixture
def default_employee():
    return Student("Vikram", "dabali", "BE", 32)

def test_Person_initialization(default_employee):
    assert default_employee.first_name == "Vikram", "First name should be Vikram"

    