# TM1 Data API Service

Python-based API for TM1 (IBM Planning Analytics) integration and data transformation.

## Project Overview Video
Watch the short introduction here:  
👉 [YouTube Link Here](https://youtu.be/Vpf2SjtueR0)

---

## Overview

This project provides a Python API layer to simplify interaction with TM1 cubes and data.

Instead of accessing TM1 directly through its interface, client applications can send API requests to retrieve and process data in a structured format.

---

## Key Features

- Extract data from TM1 cubes using MDX queries  
- Transform multidimensional data into tabular format  
- Flatten hierarchical columns for easier consumption  
- Reformat time dimensions (e.g. Period → YYYYMM)  
- Standardize column naming  
- Optional field renaming and ordering  
- Execution time tracking  
- Error handling with clear responses  

---

## What This Project Demonstrates

- Backend API development  
- Enterprise system integration (Python ↔ TM1)  
- Data transformation using pandas  

---

## Architecture
Client → Python API → TM1 (via TM1py) → Data Processing → JSON Response

---

## Tech Stack

- Python  
- TM1py  
- Pandas  
- REST API  

---

## API Example

### Request Body
```json
{
  "cube_name": "ExampleCube",
  "view_name": "ExampleView",
  "row_dim_names": ["Dim1"],
  "col_dim_names": ["Measure"],
  "field_names_dict": {
    "old_name": "new_name"
  }
}