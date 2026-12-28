{
  description = "Kelick — Obi Emeka terminal profile and KELICK services";
  # Users (no publish needed, straight from GitHub):
  #   nix run github:k3lick/kelick?dir=packaging/nix
  #   nix profile install github:k3lick/kelick?dir=packaging/nix
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAll = f: nixpkgs.lib.genAttrs systems (s: f nixpkgs.legacyPackages.${s});
    in {
      packages = forAll (pkgs: {
        default = pkgs.callPackage ./package.nix { };
        kelick = pkgs.callPackage ./package.nix { };
      });
    };
}
