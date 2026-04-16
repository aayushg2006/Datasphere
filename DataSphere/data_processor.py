import pandas as pd

def process_csv(file_path):
    """
    Reads a CSV file and returns the first 10 rows and column names.
    """
    try:
        # Read the CSV file into a Pandas DataFrame
        df = pd.read_csv(file_path)
        
        # Get column names as a list
        columns = df.columns.tolist()
        
        # Get first 10 rows and convert to list of dictionaries
        data = df.head(10).to_dict(orient='records')
        
        return {
            "status": "success",
            "columns": columns,
            "data": data
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

def preprocess_data(df):
    """Drop rows with missing values and remove exact duplicates."""
    df_clean = df.dropna().drop_duplicates()
    return df_clean

def get_aggregates(df, column_name):
    """Return Sum, Average, Min, and Max for a specific numeric column."""
    if column_name not in df.columns:
        return {"error": f"Column '{column_name}' not found."}
    
    col_data = pd.to_numeric(df[column_name], errors='coerce')
    if col_data.isnull().all() and not df[column_name].empty:
        return {"error": f"Column '{column_name}' is not numeric."}

    return {
        "sum": float(col_data.sum()) if not col_data.isnull().all() else None,
        "average": float(col_data.mean()) if not col_data.isnull().all() else None,
        "min": float(col_data.min()) if not col_data.isnull().all() else None,
        "max": float(col_data.max()) if not col_data.isnull().all() else None
    }

def get_statistics(df, column_name):
    """Return Mean, Median, Variance, and Standard Deviation for a numeric column."""
    if column_name not in df.columns:
        return {"error": f"Column '{column_name}' not found."}
        
    col_data = pd.to_numeric(df[column_name], errors='coerce')
    if col_data.isnull().all() and not df[column_name].empty:
        return {"error": f"Column '{column_name}' is not numeric."}

    return {
        "mean": float(col_data.mean()) if not col_data.isnull().all() else None,
        "median": float(col_data.median()) if not col_data.isnull().all() else None,
        "variance": float(col_data.var()) if not col_data.isnull().all() else None,
        "std_dev": float(col_data.std()) if not col_data.isnull().all() else None
    }

def apply_constraint(df, column_name, condition, value):
    """Filter the dataframe based on a constraint and return filtered data."""
    if column_name not in df.columns:
        return {"error": f"Column '{column_name}' not found.", "data": None}
        
    try:
        # Convert column to numeric if possible, else keep as is
        is_numeric = True
        try:
            pd.to_numeric(df[column_name])
            value_to_compare = float(value)
        except ValueError:
            is_numeric = False
            value_to_compare = str(value)

        # Handle basic mathematical and logical conditions
        if condition == '>':
            filtered_df = df[df[column_name] > value_to_compare]
        elif condition == '<':
            filtered_df = df[df[column_name] < value_to_compare]
        elif condition == '==':
            filtered_df = df[df[column_name] == value_to_compare]
        elif condition == '>=':
            filtered_df = df[df[column_name] >= value_to_compare]
        elif condition == '<=':
            filtered_df = df[df[column_name] <= value_to_compare]
        elif condition == '!=':
            filtered_df = df[df[column_name] != value_to_compare]
        else:
            return {"error": f"Unsupported condition: {condition}", "data": None}
            
        return {"data": filtered_df, "error": None}
    except Exception as e:
        return {"error": str(e), "data": None}
