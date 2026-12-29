"""Run the ioe_arch geometry-only preflight in a fresh Python process."""
if __name__=="__main__":
    from aisle_probes import run
    run("ioe_arch","ioe_arch_preflight.json")
