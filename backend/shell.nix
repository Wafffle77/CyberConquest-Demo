{
  pkgs ? import (fetchTarball "https://github.com/NixOS/nixpkgs/archive/nixos-unstable.tar.gz") { },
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
