"""
Native Linux System Telemetry Tool for GIGI.
Interfaces directly with psutil for OS-level CPU, RAM, Disk, and Process inspection.
"""

from typing import Dict, Any, Literal, Optional
from pydantic import BaseModel, Field
import psutil
from gigi.tools.base import BaseTool

class TelemetryInput(BaseModel):
    metric: Literal["ram", "cpu", "disk", "top_proc", "proc_filter"] = Field(
        default="top_proc",
        description="The system telemetry metric to inspect. Options: 'ram', 'cpu', 'disk', 'top_proc', 'proc_filter'."
    )
    filter_name: Optional[str] = Field(
        default=None,
        description="Optional process name filter when metric='proc_filter' (e.g., 'python', 'chrome', 'docker', 'code')."
    )

class SystemTelemetryTool(BaseTool):
    name = "get_system_telemetry"
    description = (
        "Inspect real-time Linux operating system telemetry including RAM usage, CPU load, "
        "disk space, and active processes consuming system resources."
    )
    args_schema = TelemetryInput

    def run(self, metric: str = "top_proc", filter_name: Optional[str] = None, **kwargs: Any) -> Dict[str, Any]:
        try:
            if metric == "ram":
                mem = psutil.virtual_memory()
                swap = psutil.swap_memory()
                return {
                    "status": "success",
                    "metric": "ram",
                    "total_gb": round(mem.total / (1024 ** 3), 2),
                    "used_gb": round(mem.used / (1024 ** 3), 2),
                    "available_gb": round(mem.available / (1024 ** 3), 2),
                    "percent_used": mem.percent,
                    "swap_used_percent": swap.percent
                }

            elif metric == "cpu":
                cpu_percent = psutil.cpu_percent(interval=0.2)
                cpu_count_logical = psutil.cpu_count(logical=True)
                cpu_count_physical = psutil.cpu_count(logical=False)
                load_avg = [round(x, 2) for x in psutil.getloadavg()] if hasattr(psutil, "getloadavg") else []
                return {
                    "status": "success",
                    "metric": "cpu",
                    "overall_cpu_percent": cpu_percent,
                    "physical_cores": cpu_count_physical,
                    "logical_cores": cpu_count_logical,
                    "load_average_1_5_15_min": load_avg
                }

            elif metric == "disk":
                disk = psutil.disk_usage("/")
                return {
                    "status": "success",
                    "metric": "disk",
                    "mount_point": "/",
                    "total_gb": round(disk.total / (1024 ** 3), 2),
                    "used_gb": round(disk.used / (1024 ** 3), 2),
                    "free_gb": round(disk.free / (1024 ** 3), 2),
                    "percent_used": disk.percent
                }

            elif metric == "proc_filter" and filter_name:
                query = filter_name.lower()
                matches = []
                for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info']):
                    try:
                        p_name = p.info.get('name') or ''
                        if query in p_name.lower():
                            rss_mb = round(p.info['memory_info'].rss / (1024 ** 2), 2) if p.info.get('memory_info') else 0
                            matches.append({
                                "pid": p.info['pid'],
                                "name": p_name,
                                "memory_mb": rss_mb,
                                "cpu_percent": p.info.get('cpu_percent', 0.0)
                            })
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
                return {
                    "status": "success",
                    "metric": "proc_filter",
                    "filter": filter_name,
                    "found_count": len(matches),
                    "processes": matches[:10]
                }

            else:  # top_proc default
                procs = []
                for p in psutil.process_iter(['pid', 'name', 'memory_percent', 'memory_info', 'cpu_percent']):
                    try:
                        info = p.info
                        mem_info = info.get('memory_info')
                        rss_mb = round(mem_info.rss / (1024 ** 2), 2) if mem_info else 0
                        procs.append({
                            "pid": info.get('pid'),
                            "name": info.get('name') or 'unknown',
                            "memory_mb": rss_mb,
                            "memory_percent": round(info.get('memory_percent') or 0.0, 1),
                            "cpu_percent": round(info.get('cpu_percent') or 0.0, 1)
                        })
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue

                # Sort by highest RAM usage
                sorted_procs = sorted(procs, key=lambda x: x["memory_mb"], reverse=True)[:5]
                mem = psutil.virtual_memory()

                return {
                    "status": "success",
                    "metric": "top_proc",
                    "system_memory_used_percent": mem.percent,
                    "top_memory_processes": sorted_procs
                }

        except Exception as e:
            return {
                "status": "error",
                "error_type": type(e).__name__,
                "error_message": str(e)
            }
