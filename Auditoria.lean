namespace Auditoria

inductive Estado where
  | compatible | origenInactivo | origenNoVerificable | destinoNoVerificable
  | destinoDerogado | articuloNoEncontrado
  deriving Repr, DecidableEq

structure Norma where
  derogadaDesde : Option Nat
  articulos : List Nat
  deriving Repr

structure Remision where
  origen : Nat
  versionOrigen : Nat
  destino : Nat
  articulo : Option Nat
  deriving Repr

def derogada (fecha : Nat) (n : Norma) : Bool :=
  n.derogadaDesde.any (· ≤ fecha)

def comprobar (catalogo : List (Nat × Norma)) (fecha : Nat) (r : Remision) : Estado :=
  match catalogo.lookup r.origen with
  | none => .origenNoVerificable
  | some origen =>
    if r.versionOrigen > fecha || derogada fecha origen then .origenInactivo else
    match catalogo.lookup r.destino with
    | none => .destinoNoVerificable
    | some destino =>
      if derogada fecha destino then .destinoDerogado
      else if r.articulo.any (fun a => !destino.articulos.contains a)
        then .articuloNoEncontrado else .compatible

def fechaDiscordante (fechaCitacion fechaOficial : Nat) : Bool :=
  fechaCitacion != fechaOficial

end Auditoria
