"""
Application Process Launcher Tool for GIGI.
Spawns desktop applications non-blockingly on Linux Mint / POSIX.
"""

import shutil
import subprocess
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from gigi.tools.base import BaseTool

class AppLauncherInput(BaseModel):
    name: str = Field(
        ...,
        description="The binary or application name to launch (e.g., 'google-chrome', 'code', 'postman', 'firefox', 'gedit')."
    )
    args: Optional[List[str]] = Field(
        default=None,
        description="Optional list of command line arguments for the application."
    )

class AppLauncherTool(BaseTool):
    name = "launch_app"
    description = "Launch desktop applications and developer tools natively on the Linux desktop."
    args_schema = AppLauncherInput

    def run(self, name: str, args: Optional[List[str]] = None, **kwargs: Any) -> Dict[str, Any]:
        try:
            # Check if application binary exists in PATH
            app_path = shutil.which(name)
            cmd = [app_path or name]
            if args:
                cmd.extend(args)

            # Spawn application detached in background without blocking Python thread
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True
            )

            return {
                "status": "success",
                "app": name,
                "pid": process.pid,
                "message": f"Successfully launched {name} with PID {process.pid}."
            }
        except FileNotFoundError:
            return {
                "status": "error",
                "error_type": "FileNotFoundError",
                "error_message": f"Application binary '{name}' was not found in system PATH."
            }
        except Exception as e:
            return {
                "status": "error",
                "error_type": type(e).__name__,
                "error_message": f"Failed to launch application '{name}': {str(e)}"
            }
