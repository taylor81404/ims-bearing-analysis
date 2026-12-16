"""
Author: Evan Madrid, for collaboration with Taylor Terry and Ioaniss Magkaniotis on IMS-Bearing-Analysis
Date Created: 11/30/26
File Name: data_loader.py
Description: This module reads one recording from 'Test 2' folder as a finite float area shaped (20480, 4) in IMS Bearing dataset, thus performing loading and validation.
In addition, it implements a chronological dataset generator for applications in analysis and visualization. 

This module is comprised of a total of five functions:
    Nonlocal:
        _is_ignored(): ignore specific documents such as 'readme', 'desktop.ini', "thumbs.db" to validate format against README distributed with dataset
        _list_dataset_recordings(): establishes directory and initializes recordings list to be utilized in load_dataset()
        _stream(): streams list of recordings one at a time for load_dataset()
    Local:
        load_bearing_file(): Performs loading and validation of 'Test 2' Data
        load_dataset(): Implements chronological dataset generator 
Dataset is processed one file to 2D array at a time using numpy.

IMS readings proccessed as float32. Vibration signal readings at each point are recorded to the thousandths-place.
    Therefore, seven digits of precision will yield no estimation errors. Memory usage in data loading is reduced
    while completing task effectively.
"""
from collections.abc import Iterator 
from datetime import datetime
from pathlib import Path
import numpy as np

N_POINTS = 20480
N_CHANNELS = 4
TIMESTAMP_FMT = "%Y.%m.%d.%H.%M.%S"

IGNORED_PREFIXES = (".", "readme") 
IGNORED_NAMES = {"desktop.ini", "thumbs.db"}

def _is_ignored(path: Path) -> bool:
    """
    This function allows module to ignore specific documents such as 'readme', 'desktop.ini', "thumbs.db".
    The README and other arbitrary documents are ignored using tuple IGNORED_PREFIXES and the startswith() function, as well as matching the name of the file with the
    names listed in IGNORED_NAMES set. Function also skips subdirectories.
    """
    name = path.name.lower()
    return (not path.is_file()
            or name.startswith(IGNORED_PREFIXES)
            or name in IGNORED_NAMES)

def _list_dataset_recordings(directory: str) -> list[tuple[datetime, Path]]:
    """
    Function establishes directory which contains the dataset and raises FileNotFoundError if the directory is invalid. Implements try/except mechanism to iterate through
    the folder containing test data and appends the recordings to an empty list to be read in the load_dataset() function. ValueError is raised for invalid recording filename.
    ValueError is also raised if no recordings are found in the folder. 
    Function returns sorted list by first column. In dataset folder, all recording filenames are time stamps and therefore alphabetical order is chronological order.
    """
    folder = Path(directory)
    if not folder.is_dir():
        raise FileNotFoundError(f"Directory not found: {folder}")

    recordings = [] # initialize empty list
    for p in folder.iterdir():
        if _is_ignored(p):
            continue
        try:
            recordings.append((datetime.strptime(p.name, TIMESTAMP_FMT), p)) #appends tuple by file name and timestamp, and path
        except ValueError as e:
            raise ValueError(f"Invalid recording filename: {p.name}") from e 

    if not recordings:
        raise ValueError(f"No recordings found in {folder}.")
    recordings.sort(key=lambda r: r[0]) 
    return recordings


def load_bearing_file(filepath: str) -> np.ndarray:
    """
    Function reads one Test 2 recording as a finite float array shaped (20480, 4).

    Function uses pathlib and Raises FileNotFoundError for missing files and ValueError for
    nonnumeric/nonfinite values or unexpected dimensions.
    """
    path = Path(filepath)
    if not path.is_file(): # unable to find recording in path
        raise FileNotFoundError(f"Recording not found in {path}!")
    try:
        arr = np.loadtxt(path, dtype=np.float32, ndmin=2)
    except ValueError as e:
        raise ValueError(f"ValueError for {path.name}, nonnumeric data ({e}).") from e
    if arr.shape[0] < N_POINTS:
        raise ValueError(f"ValueError for {path.name}, file is too short, less than {N_POINTS} points!")
    if arr.shape != (N_POINTS, N_CHANNELS): # array shape does not contain 20480 points, 4 channels
        raise ValueError(f"ValueError for {path.name}, expected {(N_POINTS, N_CHANNELS)}; received {arr.shape}")
    if not np.isfinite(arr).all(): # account for infinite/nonfinite array
        raise ValueError(f"ValueError for {path.name}, contains Nan or inf values")   
    return arr

def _stream(recordings):
    """
    This function yields (naive recording datetime, measurements) in chronological order and
    parses YYYY.MM.DD.HH.MM.SS filenames; streaming one recording at a time.
    """
    for ts, path in recordings:
        yield ts, load_bearing_file(path)
def load_dataset(directory: str) -> Iterator[tuple[datetime, np.ndarray]]:
    """
    This function calls _stream(recordings) function; specifically to stream recordings as formatted
    in _list_dataset_recordings() function with respect to the directory containing the dataset folder.
    Missing directories raise FileNotFoundError; empty datasets or malformed recording names raise ValueError.
    Corrupted data is not silently omitted.
    """
    return _stream(_list_dataset_recordings(directory))

