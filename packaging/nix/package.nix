# Nix package. Works via flake.nix beside this file, or nixpkgs PR
# (free, review applies) for official inclusion.
{ lib, python3Packages, fetchPypi }:

python3Packages.buildPythonApplication rec {
  pname = "kelick";
  version = "1.4.0";
  pyproject = true;

  src = fetchPypi {
    inherit pname version;
    hash = "sha256-qDAZEZA8L6u7LeOvdWxipGFDHdSxJg7N5iMLRwLhRz4=";
  };

  build-system = [ python3Packages.setuptools ];

  meta = {
    description = "Obi Emeka (Kelick) bio, works, links and KELICK services in your terminal";
    homepage = "https://kelickhub.com.ng";
    license = lib.licenses.mit;
    mainProgram = "kelick";
  };
}
