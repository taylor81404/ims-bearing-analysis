"""
Author: Evan Madrid
Date Created: 12/7/26
File Name: test_loader.py
Description: This module tests src.data_loader.py with tmp_path and small generated files, and is comprised of a total of eleven functions:
    Test file creation functions:
    make_recording()
	dataset_dir()

    'data_loader' test functions:
	test_is_ignored()
	test_list_dataset_recordings()
	test_load_bearing_file()
	test_stream()
	test_load_dataset()

    Exception-handling test functions:
    test_load_bearing_file_too_short()
    test_list_dataset_recordings_errors()
	test_load_bearing_file_errors()
	test_load_dataset_errors()

"""
import pytest
from datetime import datetime
from pathlib import Path
from src.data_loader import (
                         _is_ignored,
                         _list_dataset_recordings,
                         load_bearing_file,
                         _stream,
                         load_dataset
                         )
import numpy as np

ROWS, COLS = 20480, 4

def make_recording(directory, name, base=0.0, rows=ROWS, cols=COLS):
    """
    Function writes one fake recording; column k holds the constant base + k.
    """
    data = np.tile(base + np.arange(cols, dtype=float), (rows, 1))
    path = Path(directory) / name
    np.savetxt(path, data, fmt="%.3f")
    return path

@pytest.fixture
def dataset_dir(tmp_path):
    """
    Function creates 3 valid recordings (written out of order) plus files the loader must ignore.
    """
    make_recording(tmp_path, "2004.02.12.10.52.39", base=20)
    make_recording(tmp_path, "2004.02.12.10.32.39", base=0)
    make_recording(tmp_path, "2004.02.12.10.42.39", base=10)
    (tmp_path / "README.pdf").write_text("not a recording")
    (tmp_path / ".hidden").write_text("x")
    (tmp_path / "desktop.ini").write_text("x")
    (tmp_path / "Thumbs.db").write_text("x")
    (tmp_path / "subfolder").mkdir()
    return tmp_path

@pytest.mark.parametrize("name, expected", [
    ("desktop.ini", True),
    ("Thumbs.db", True),
    (".DS_Store", True),
    ("README.pdf", True),
    ("2004.02.12.10.32.39", False),
    ])
def test_is_ignored(tmp_path, name, expected):
    """
    Function tests _is_ignored() function on whether it checks and ignores the designated test files.
    """
    print("running test to determine whether file is ignored by name: ")
    path = tmp_path / name
    path.write_text("x")              # _is_ignored checks is_file(), so the file must exist
    assert _is_ignored(path) is expected
    print("running test to determine whether subfolder in directory is ignored: ")
    path2 = tmp_path / "subfolder"
    path2.mkdir()
    assert _is_ignored(path2) is True
    
def test_list_dataset_recordings(dataset_dir):
    """
    Function tests _list_dataset_recordings() function on ability to sort test files into chronological order.
    """
    result = _list_dataset_recordings(dataset_dir)
    expected = [
        (datetime(2004, 2, 12, 10, 32, 39), dataset_dir / "2004.02.12.10.32.39"),
        (datetime(2004, 2, 12, 10, 42, 39), dataset_dir / "2004.02.12.10.42.39"),
        (datetime(2004, 2, 12, 10, 52, 39), dataset_dir / "2004.02.12.10.52.39")
    ]
    assert result == expected

def test_list_dataset_recordings_errors(tmp_path):
    """
    Function tests exception handling of _list_dataset_recordings() for missing folder, empty folder, and arbitrary ValueError in test file reading.
    Error types are: FileNotFoundError, ValueError
    """
    print("running missing folder test: ")
    with pytest.raises(FileNotFoundError):
        _list_dataset_recordings(tmp_path / "doesnotexist")          
    print("running empty folder - ValueError test: ")
    with pytest.raises(ValueError):
        _list_dataset_recordings(tmp_path)
    print("running notes.txt only - ValueError test: ")
    (tmp_path / "notes.txt").write_text("hello")
    with pytest.raises(ValueError):
        _list_dataset_recordings(tmp_path)        
    pass

def test_load_bearing_file_too_short(tmp_path):
    """
    Function tests added exception test if file size is too short (<20480 points)
    """
    short = make_recording(tmp_path, "2004.02.12.10.42.39", rows=10)
    with pytest.raises(ValueError, match="too short"):
        load_bearing_file(str(short))

def test_load_bearing_file(tmp_path):
    """
    Function tests load_bearing_file() function on full-shape recording to validate the (20480, 4) contract.
    """
    path = make_recording(tmp_path, "2004.02.12.10.32.39", base=10)
    arr = load_bearing_file(str(path))    # str on purpose: the contract says str
    print("testing ability of full-shape recording tests to validate the (20480, 4) contract: ")
    assert arr.shape == (ROWS, COLS)
    assert np.isfinite(arr).all()
    assert np.array_equal(arr[0], [10, 11, 12, 13])
    assert np.array_equal(arr[-1], [10, 11, 12, 13])
    print("testing that recorded IMS readings are converted to float32 array scalars.")
    assert arr.dtype == np.float32
    assert isinstance(arr[0,0], np.float32)    
    

def test_load_bearing_file_bad_input(tmp_path):
    """
    Function tests exception handling of load_bearing_file() for missing folder and arbitrary ValueError in test file reading.
    Error types are: FileNotFoundError, ValueError
    """

    print("running missing file test: ")
    with pytest.raises(FileNotFoundError):
        load_bearing_file(tmp_path / "doesnotexist")
    print("running ValueError test: ")
    junkrecord = tmp_path / "2004.02.12.10.32.39"
    junkrecord.write_text("junk.")
    with pytest.raises(ValueError):
        load_bearing_file(str(junkrecord))

def test_stream(tmp_path):
    """
    Function tests _stream() function on ability to accurately yield (naive recording datetime, measurements) in chronological order and
    parse YYYY.MM.DD.HH.MM.SS filenames.
    """
    print("testing _stream() function for full-shape test files: ")
    p1 = make_recording(tmp_path, "2004.02.12.10.32.39", base=0)
    p2 = make_recording(tmp_path, "2004.02.12.10.42.39", base=10)
    pairs = [(datetime(2004, 2, 12, 10, 32, 39), p1),
             (datetime(2004, 2, 12, 10, 42, 39), p2)]
    result = list(_stream(pairs))
    assert len(result) == 2
    assert result[0][0] == datetime(2004, 2, 12, 10, 32, 39)
    assert result[1][0] == datetime(2004, 2, 12, 10, 42, 39)
    assert result[1][1].shape == (ROWS, COLS)

def test_load_dataset(dataset_dir):
    """
    Function tests load_dataset() function on exclusion of time zone data in timestamps for test data as well as array shape and value consistency across all files.
    """

    print("testing whether README, .hidden, and other files were skipped: ")
    result = list(load_dataset(str(dataset_dir)))
    assert len(result) == 3               # README, .hidden, etc. were skipped
    timestamps = [ts for ts, arr in result]
    timestamps = [ts for ts, arr in result]
    print("testing absence of timezone data: ")
    assert timestamps == [
        datetime(2004, 2, 12, 10, 32, 39),
        datetime(2004, 2, 12, 10, 42, 39),
        datetime(2004, 2, 12, 10, 52, 39),
    ]
    assert all(ts.tzinfo is None for ts in timestamps)
    print("testing array shape and values consistency: ")
    for (ts, arr), base in zip(result, [0, 10, 20]):
        assert arr.shape == (ROWS, COLS)
        assert np.array_equal(arr[0], [base, base + 1, base + 2, base + 3])

def test_load_dataset_errors(tmp_path):
    """
    Function tests exception handling of load_dataset() for missing folder and ValueError with respect to generator-behavior of the function in file reading.
    Error types are: FileNotFoundError, ValueError
    """
    print("running missing file test: ")
    with pytest.raises(FileNotFoundError):
        load_dataset(tmp_path / "doesnotexist") 
    print("running ValueError test with respect to generator-behavior: ")
    (tmp_path / "2004.02.12.10.32.39").write_text("abc def\n")   # valid name, bad contents
    gen = load_dataset(str(tmp_path)) # should not raise error
    with pytest.raises(ValueError):
        list(gen) # should raise error

