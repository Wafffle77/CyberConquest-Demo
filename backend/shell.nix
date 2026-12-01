{
  pkgs ? import <nixpkgs> { },
}:

pkgs.mkShell {
  name = "dev";
  buildInputs = with pkgs; [
    python314
    #python3Packages.virtualenv
    python314Packages.starlette
    python314Packages.pydantic
    python314Packages.fastapi
    uv
  ];
  shellHook = ''
    uv run fastapi dev
    exit
  '';
}
