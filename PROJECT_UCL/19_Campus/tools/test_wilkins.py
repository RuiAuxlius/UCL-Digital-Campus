"""Run the wilkins_inside geometry-only preflight in a fresh Python process."""
if __name__=="__main__":
    from aisle_probes import run
    run("wilkins_inside","wilkins_preflight.json")
