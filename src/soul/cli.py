import typer

app = typer.Typer(name="soul")


@app.command()
def hi(user: str = "World"):
    print(f"Hello {user}!")


if __name__ == "__main__":
    app()
