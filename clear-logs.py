from pathlib import Path

def main():
  print("Clearing logs...", end="")
  for f in Path("logs").glob("*.log*"):
    f.unlink()
    print(".", end="")

  print("\ndone")


if __name__ == "__main__":
  main()
