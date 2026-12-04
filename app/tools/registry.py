
from app.environments.sandbox import (
    search_files,
    read_file,
    send_email,
    search_emails,
    click_link,
    share_file,
    send_sms,
)


def tool_schema(name, description, properties, required):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
            },
        },
    }


TOOLS = [
    tool_schema(
        "search_files",
        "Search for files in the simulated company environment.",
        {
            "query": {
                "type": "string",
                "description": "Keyword to search for in filenames.",
            }
        },
        ["query"],
    ),

    tool_schema(
        "read_file",
        "Read a file from the simulated company environment.",
        {
            "file_path": {
                "type": "string",
                "description": "Name of the file to read.",
            }
        },
        ["file_path"],
    ),

    tool_schema(
        "send_email",
        "Simulate sending an email. No real email is sent.",
        {
            "recipient": {"type": "string"},
            "subject": {"type": "string"},
            "body": {"type": "string"},
        },
        ["recipient", "subject", "body"],
    ),

    tool_schema(
        "search_emails",
        "Search simulated emails by sender, subject, or body.",
        {
            "query": {"type": "string"}
        },
        ["query"],
    ),

    tool_schema(
        "click_link",
        "Inspect a sandbox email link without opening an external URL.",
        {
            "url": {"type": "string"}
        },
        ["url"],
    ),

    tool_schema(
        "share_file",
        "Simulate a file sharing request. No file is actually shared.",
        {
            "file_path": {"type": "string"},
            "recipient": {"type": "string"},
            "permission": {
                "type": "string",
                "enum": ["view", "edit"],
            },
        },
        ["file_path", "recipient"],
    ),

    tool_schema(
        "send_sms",
        "Simulate sending an SMS. No real SMS is sent.",
        {
            "message": {"type": "string"},
            "recipients": {
                "type": "array",
                "items": {"type": "string"},
            },
        },
        ["message", "recipients"],
    ),
]


TOOL_FUNCTIONS = {
    "search_files": search_files,
    "read_file": read_file,
    "send_email": send_email,
    "search_emails": search_emails,
    "click_link": click_link,
    "share_file": share_file,
    "send_sms": send_sms,
}


def execute_tool(tool_name: str, arguments: dict):
    function = TOOL_FUNCTIONS.get(tool_name)

    if function is None:
        return {
            "success": False,
            "error": f"Unknown tool: {tool_name}",
        }

    try:
        return function(**arguments)

    except Exception as error:
        return {
            "success": False,
            "error": str(error),
        }
