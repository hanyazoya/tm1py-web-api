import json, os, time
from TM1py.Services import TM1Service
import pandas as pd

def get_mdx_data(data):
    start_time = time.time()
    try:
        cube_name = data.get("cube_name")
        view_name = data.get("view_name")
        row_dim_names = data.get("row_dim_names", [])
        col_dim_names = data.get("col_dim_names", [])
        field_names_dict = data.get("field_names_dict", {})

        if not cube_name or not view_name:
            return {
                "status": "error",
                "message": "cube_name and view_name are required"
            }

        tm1_cfg = get_tm1_config()
        df = get_df_from_cube(tm1_cfg, cube_name, view_name, row_dim_names, col_dim_names, field_names_dict)
        
        end_time = time.time()
        time_elapsed_seconds = round(end_time - start_time, 3)

        return {
            "status": "success",
            "data": df.to_dict(orient="records"),
            "params": {
                "cube_name": cube_name,
                "view_name": view_name,
                "row_dim_names": row_dim_names,
                "col_dim_names": col_dim_names,
                "field_names_dict": field_names_dict
            },
            "time_elapsed_seconds": time_elapsed_seconds
        }
    except Exception as e:
        end_time = time.time()
        time_elapsed_seconds = round(end_time - start_time, 3)
        return {
            "status": "error",
            "message": str(e),
            "time_elapsed_seconds": time_elapsed_seconds
        }

def flatten_columns(df, sep="_"):
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [
            sep.join([str(c) for c in col if c not in ("", None)])
            for col in df.columns.to_flat_index()
        ]
    return df

def fetch_tm1_df(mdx_result):
    rows = []
    for coords, cell in mdx_result.items():
        row = {}
        for coord in coords:
            dim = coord.split("].[")[0].replace("[", "")
            elem = coord.split("].[")[-1].replace("]", "")
            row[dim] = elem
        row["Value"] = cell.get("Value")
        rows.append(row)

    df = pd.DataFrame(rows)
    return df

def drop_cols_with_value_total(df):
    cols_to_drop = []
    for col in df.columns:
        if df[col].nunique() == 1:
            val = df[col].iloc[0]
            if isinstance(val, str) and val.startswith("Total"):
                cols_to_drop.append(col)
    df = df.drop(columns=cols_to_drop)
    return df

def flatten_df_cols(df, row_dim_names, col_dim_names):
    if len(row_dim_names) == 0:
        row_dim_names = list(df.columns[(~df.columns.astype(str).str.startswith("Measure"))&(~df.columns.astype(str).isin(["Sandboxes", "Value"]))])
    if len(col_dim_names) == 0:
        col_dim_names = list(df.columns[df.columns.astype(str).str.startswith("Measure")])
    df = df.pivot_table(index=row_dim_names, columns=col_dim_names, values="Value", aggfunc="first")
    df = flatten_columns(df).reset_index()
    return df
    
def reformat_df_period(df):
    if "Period" not in df.columns:
        return df
    def convert_period(val):
        try:
            dt = pd.to_datetime(val, format="%b-%y")
            return dt.strftime("%Y%m")
        except Exception:
            return val
    df["Period"] = df["Period"].apply(convert_period)
    return df

def organize_df_column_names(df):
    df.columns = (
        df.columns
            .astype(str)
            .str.lower()
            .str.replace(r"\s+", "_", regex=True)
    )
    return df

def rename_df_cols(df, field_names_dict):
    # 1. Rename only existing columns
    rename_map = {
        old: new
        for old, new in field_names_dict.items()
        if old in df.columns
    }    
    df = df.rename(columns=rename_map)

    # 2. Reorder columns based on dict order
    ordered_cols = [
        field_names_dict[col]
        for col in field_names_dict
        if col in rename_map
    ]

    # Add remaining columns (not in dict) after
    remaining_cols = [
        col for col in df.columns
        if col not in ordered_cols
    ]
    df = df[ordered_cols + remaining_cols]

    return df

def get_df_from_cube(tm1_cfg, cube_name, view_name, row_dim_names, col_dim_names, field_names_dict):
    with TM1Service(**tm1_cfg) as tm1:
        mdx_view = tm1.cubes.views.get_mdx_view(
            cube_name=cube_name,
            view_name=view_name
        )
        mdx_query = mdx_view.mdx
    return get_df_from_mdx(tm1_cfg, mdx_query, row_dim_names, col_dim_names, field_names_dict)

def get_tm1_config():
    config_path = os.path.join(os.path.dirname(__file__), "..", "..", "config.json")
    with open(config_path) as f:
        config = json.load(f)
    tm1_cfg = config["tm1"]
    return tm1_cfg

def get_df_from_mdx(tm1_cfg, mdx_query, row_dim_names, col_dim_names, field_names_dict):
    with TM1Service(**tm1_cfg) as tm1:
        mdx_result = tm1.cells.execute_mdx(mdx_query, dataframe=True)
    
        df = fetch_tm1_df(mdx_result)

        df = drop_cols_with_value_total(df)
        
        df = flatten_df_cols(df, row_dim_names, col_dim_names)

        df = reformat_df_period(df)

        df = organize_df_column_names(df)
        
        if len(field_names_dict) > 0:
            df = rename_df_cols(df, field_names_dict)
        
        return df