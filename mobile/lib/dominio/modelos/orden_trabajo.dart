// Los mismos límites que valida el backend (pruebas con usuarios, 29/10/2026)
const maxHorasPorPaso = 12.0; // planificadas por el supervisor o trabajadas por el técnico
const maxDescripcionPaso = 500; // descripción de un paso de la OT
const maxDescripcionRedactada = 2000; // lo que escribe el técnico; también es el máximo para estandarizar
const maxDescripcionCierre = 4000; // el texto estandarizado puede quedar algo más largo
// pedido de la segunda institución (29/11/2026): la cuadrilla es el líder más hasta 3 técnicos de apoyo.
// Solo lo limita la app; el backend acepta cualquier cantidad
const maxTecnicosCuadrilla = 4;

class UbicacionTecnica {
  const UbicacionTecnica({
    required this.id,
    required this.sector,
    this.subsector,
    this.sistema,
    this.subsistema,
  });

  final String id;
  final String sector;
  final String? subsector;
  final String? sistema;
  final String? subsistema;

  List<String> get niveles => [sector, subsector, sistema, subsistema]
      .whereType<String>()
      .where((n) => n.isNotEmpty)
      .toList();

  String get ruta => niveles.join(' / ');

  String get nombreCorto => niveles.last;

  String get resumen => niveles.skip(niveles.length > 1 ? niveles.length - 2 : 0).join(' · ');
}

class CierrePaso {
  const CierrePaso({
    required this.id,
    required this.fechaHoraNotificacion,
    required this.tiempoRealTrabajado,
    required this.trabajoFinalizado,
    required this.sinTrabajoRealizado,
    required this.resultadoTrabajo,
    required this.descripcionTrabajoRealizado,
  });

  final String id;
  final DateTime fechaHoraNotificacion;
  final double tiempoRealTrabajado;
  final bool trabajoFinalizado;
  final bool sinTrabajoRealizado;
  final String resultadoTrabajo;
  final String descripcionTrabajoRealizado;
}

class PasoOt {
  const PasoOt({
    required this.id,
    required this.numeroPaso,
    required this.descripcion,
    required this.claveControl,
    this.horasPlanificadas,
    this.cierre,
  });

  final String id;
  final int? numeroPaso; // los pasos de seguridad no llevan número
  final String descripcion;
  final String claveControl;
  final double? horasPlanificadas;
  final CierrePaso? cierre;

  bool get esPm01 => claveControl == 'PM01';
  bool get cerrado => cierre != null;
}

/// Un técnico de la cuadrilla, tal como se muestra en el cuadro "Coordinación" del detalle
class TecnicoDeOt {
  const TecnicoDeOt({required this.nombre, required this.profesion, this.id, this.usuarioId});

  final String nombre;
  final String profesion;
  final String? id;
  final String? usuarioId; // se compara con la sesión para saber si el técnico conectado es el líder
}

class OrdenTrabajo {
  const OrdenTrabajo({
    required this.id,
    required this.titulo,
    required this.tipoDeOrden,
    required this.tecnicoAsignadoId,
    required this.prioridad,
    required this.estatus,
    required this.estatusEquipo,
    required this.fechaInicPlanif,
    required this.fechaFinPlanif,
    required this.pasos,
    this.ubicacion,
    this.tecnico,
    this.tecnicosApoyo = const [],
    this.fechaCierre,
  });

  final String id;
  final String titulo;
  final String tipoDeOrden;
  final String tecnicoAsignadoId;
  final int prioridad;
  final String estatus;
  final bool estatusEquipo;
  final DateTime fechaInicPlanif;
  final DateTime fechaFinPlanif;
  final DateTime? fechaCierre;
  final UbicacionTecnica? ubicacion;
  final TecnicoDeOt? tecnico; // el líder de la cuadrilla; puede faltar en una OT guardada antes de este cambio
  final List<TecnicoDeOt> tecnicosApoyo; // el resto de la cuadrilla: ven la OT pero no la cierran
  final List<PasoOt> pasos;

  List<TecnicoDeOt> get cuadrilla => [?tecnico, ...tecnicosApoyo];

  /// Solo el líder cierra los pasos. Si falta el dato (una OT guardada en el celular antes de la cuadrilla,
  /// o la sesión todavía sin perfil) se deja cerrar, como antes, y el backend decide
  bool esLider(String usuarioId) =>
      usuarioId.isEmpty || tecnico?.usuarioId == null || tecnico!.usuarioId == usuarioId;

  double get horasPlanificadas => pasos
      .where((p) => p.esPm01)
      .fold(0, (total, p) => total + (p.horasPlanificadas ?? 0));

  int get pm01Total => pasos.where((p) => p.esPm01).length;
  int get pm01Cerrados => pasos.where((p) => p.esPm01 && p.cerrado).length;
}

class PasoNuevo {
  const PasoNuevo({
    required this.descripcion,
    required this.claveControl,
    this.horasPlanificadas,
  });

  final String descripcion;
  final String claveControl;
  final double? horasPlanificadas;
}
