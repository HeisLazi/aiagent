import os
import stat


schema_get_files_info = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "Lists entries in a directory, including their sizes and directory status.",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory relative to the workspace root. Use '.' for the root or 'pkg' for its pkg subdirectory.",
                },
            },
        },
    },
}


def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        working_dir_abs = os.path.realpath(os.path.abspath(working_directory))
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        target_dir = os.path.realpath(target_dir)

        if os.path.commonpath([working_dir_abs, target_dir]) != working_dir_abs:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        lines = []
        with os.scandir(target_dir) as entries:
            for entry in sorted(entries, key=lambda item: item.name):
                metadata = entry.stat(follow_symlinks=False)
                is_dir = stat.S_ISDIR(metadata.st_mode)
                lines.append(
                    f"- {entry.name}: file_size={metadata.st_size} bytes, is_dir={is_dir}"
                )
        return "\n".join(lines)
    except (OSError, ValueError) as error:
        return f'Error: Cannot list "{directory}": {error}'
