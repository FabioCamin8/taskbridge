"""TaskBridge: MCP gateway, outbound node and harness adapters for cross-harness delegation."""

__version__ = "0.1.0"

FINAL_STATES = frozenset({"succeeded", "failed", "cancelled", "timed_out"})
MAX_DEPTH = 3
