import Hechos

open Hechos

inductive Diagnostico where
  | compatible
  | discordanciaMaterial
  | reubicacionPorReforma
  | cambioDeFacultad
  | sustitucionExpresa
  | requiereCotejo
  deriving DecidableEq, Repr

def cotejarAnio (literal porContexto : Nat) (articulos : List Nat) : Diagnostico :=
  if articulos != [32, 33] then .requiereCotejo
  else if literal == porContexto then .compatible
  else .discordanciaMaterial

theorem hunosa_anio_distinto_en_receptora :
    hunosaReceptoraActual = 2007 ∧ hunosaLeyDeLosEncargos = 2017 ∧
    cotejarAnio hunosaReceptoraActual hunosaLeyDeLosEncargos hunosaArticulosActuales =
    .discordanciaMaterial := by decide

theorem hunosa_portadoras_y_receptora_discrepan_en_2020 :
    hunosaPortadora2020 ≠ hunosaReceptora2020 ∧
    hunosaPortadora2022 = hunosaReceptoraActual ∧
    hunosaReceptora2020 = hunosaReceptoraActual := by decide

theorem hunosa_encaja_en_articulos_de_medios_propios :
    hunosaObjeto32 = "Artículo 32. Encargos de los poderes adjudicadores a medios propios personificados." ∧
    hunosaObjeto33 = "Artículo 33. Encargos de entidades pertenecientes al sector público que no tengan la consideración de poder adjudicador a medios propios personificados." := by
  decide

theorem hunosa_dos_redacciones :
    hunosaVigenciaInicial = 20200402 ∧ hunosaVigenciaActual = 20230101 ∧
    hunosaVigenciaInicial < hunosaVigenciaActual ∧ hunosaVigenciaActual ≤ corte := by decide

def procedimientoReglamentario (rubrica : String) : Bool :=
  rubrica == "Artículo 24. Del procedimiento de elaboración de los reglamentos." ||
  rubrica == "Artículo 26. Procedimiento de elaboración de normas con rango de Ley y reglamentos."

def cotejarProcedimiento (antes ahora alternativa : String) (cita evidencia : Nat) : Diagnostico :=
  if ¬ procedimientoReglamentario antes then .requiereCotejo
  else if procedimientoReglamentario ahora then .compatible
  else if procedimientoReglamentario alternativa && cita != evidencia then .reubicacionPorReforma
  else .requiereCotejo

theorem lgs_reubicacion_en_otra_disposicion :
    lgsArticuloActual = 24 ∧
    cotejarProcedimiento gobiernoRubro24Antes gobiernoRubro24Ahora gobiernoRubro26Ahora
      lgsArticuloActual 26 = .reubicacionPorReforma := by decide

theorem lgs_cita_conservada_y_aplicacion_administrativa :
    lgsArticuloInicial = lgsArticuloActual ∧
    gobiernoAplicacionOrden = [lgsArticuloActual, 26] ∧
    gobiernoRubro26Inicial = gobiernoRubro26Ahora ∧
    gobiernoRecodificacion = 20161002 ∧ gobiernoConsultaReformada = 20250403 := by decide

theorem lgs_condiciones_de_la_orden_se_conservan :
    lgsInformes = "previo informe de los servicios jurídicos y de la Intervención Delegada correspondiente" ∧
    lgsPublicacion = "serán objeto de publicación en el \"Boletín Oficial del Estado\"" ∧
    lgsExcepcionSectorial = "No será necesaria la promulgación de orden ministerial cuando las normas sectoriales específicas" := by decide

def cotejarFacultad (antes ahora designacion alzamiento : Bool) : Diagnostico :=
  if antes && !ahora && designacion && alzamiento then .cambioDeFacultad
  else if antes && ahora then .compatible
  else .requiereCotejo

theorem subasta_destino_existente_y_facultad_reformada :
    subastaDestino = 671 ∧ subastaDerechoAcreedorAlOrigen = true ∧
    cotejarFacultad subastaDerechoAcreedorAntes subastaDerechoAcreedorAhora
      subastaDesignaEjecutado subastaAlzamientoAInstancia = .cambioDeFacultad := by decide

theorem subasta_fecha_coherente_en_reforma_y_transitoria :
    subastaVigenciaLCSP = 20180309 ∧ subastaVigenciaLECReforma = 20250403 ∧
    subastaVigenciaDT = subastaVigenciaLECReforma ∧ subastaVigenciaLO = subastaVigenciaDT ∧
    subastaCriterioDT = "procedimientos incoados con posterioridad a su entrada en vigor" := by decide

inductive Redaccion671 where
  | anterior | reformada | verificarIncoacion
  deriving DecidableEq, Repr

-- A resolución de día, la igualdad no identifica por sí sola el instante de incoación.
def version671 (incoacion vigencia : Nat) : Redaccion671 :=
  if incoacion < vigencia then .anterior
  else if vigencia < incoacion then .reformada
  else .verificarIncoacion

theorem subasta_seleccion_temporal_por_incoacion :
    version671 20250402 subastaVigenciaLECReforma = .anterior ∧
    version671 20250404 subastaVigenciaLECReforma = .reformada ∧
    version671 20250403 subastaVigenciaLECReforma = .verificarIncoacion := by decide

theorem subasta_previa_a_la_reforma (incoacion : Nat)
    (anterior : incoacion < subastaVigenciaLECReforma) :
    version671 incoacion subastaVigenciaLECReforma = .anterior := by
  simp [version671, anterior]

def cotejarSupletoriedad (literal derogada : List Nat) (reglaExpresa : Bool)
    (fechaDerogacion fechaSustitucion fechaCorte : Nat) : Diagnostico :=
  if literal != derogada || fechaCorte < fechaDerogacion then .compatible
  else if reglaExpresa && fechaSustitucion ≤ fechaCorte then .sustitucionExpresa
  else .requiereCotejo

theorem sindicatura_reconduccion_de_la_referencia_estatal :
    cotejarSupletoriedad sindicaturaCitaEstatal sindicaturaDerogada sindicaturaSustitucionExpresa
      sindicaturaFechaDerogacionGeneral sindicaturaFechaSustitucion corte =
    .sustitucionExpresa := by decide

theorem sindicatura_limites_materiales_y_temporales :
    sindicaturaCitaAutonomica = [2, 1995] ∧ sindicaturaCitaEstatal = [30, 1992] ∧
    sindicaturaSupletoriaNoFiscalizadora = true ∧ sindicaturaFiscalizacionReglaSeparada = true ∧
    sindicaturaVigenciaOrigen = 20030423 ∧ sindicaturaFechaDerogacionGeneral = 20161002 ∧
    sindicaturaFechaSustitucion = 20161002 ∧
    sindicaturaReservaLPAC = true ∧ sindicaturaReservaLRJSP = true ∧
    sindicaturaDTIniciados = true ∧ sindicaturaDTRecursos = true := by decide

theorem sindicatura_antes_de_la_derogacion :
    cotejarSupletoriedad sindicaturaCitaEstatal sindicaturaDerogada sindicaturaSustitucionExpresa
      sindicaturaFechaDerogacionGeneral sindicaturaFechaSustitucion 20161001 =
    .compatible := by decide

-- Controles de resultado: la presencia del mismo artículo y una derogación sin regla
-- expresa no fuerzan por sí solas la clasificación observada.
theorem contrapruebas :
    cotejarAnio hunosaLeyDeLosEncargos hunosaLeyDeLosEncargos hunosaArticulosActuales = .compatible ∧
    cotejarProcedimiento gobiernoRubro24Antes gobiernoRubro24Antes gobiernoRubro26Ahora 24 26 = .compatible ∧
    cotejarFacultad true true true true = .compatible ∧
    cotejarSupletoriedad sindicaturaCitaEstatal sindicaturaDerogada false
      sindicaturaFechaDerogacionGeneral sindicaturaFechaSustitucion corte = .requiereCotejo := by decide

#eval [
  cotejarAnio hunosaReceptoraActual hunosaLeyDeLosEncargos hunosaArticulosActuales,
  cotejarProcedimiento gobiernoRubro24Antes gobiernoRubro24Ahora gobiernoRubro26Ahora lgsArticuloActual 26,
  cotejarFacultad subastaDerechoAcreedorAntes subastaDerechoAcreedorAhora subastaDesignaEjecutado subastaAlzamientoAInstancia,
  cotejarSupletoriedad sindicaturaCitaEstatal sindicaturaDerogada sindicaturaSustitucionExpresa
    sindicaturaFechaDerogacionGeneral sindicaturaFechaSustitucion corte
]
