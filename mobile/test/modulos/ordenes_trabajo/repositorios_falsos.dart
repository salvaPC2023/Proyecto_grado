import 'package:maintenance_app/dominio/errores.dart';
import 'package:maintenance_app/dominio/modelos/descripcion_estandarizada.dart';
import 'package:maintenance_app/dominio/modelos/orden_trabajo.dart';
import 'package:maintenance_app/dominio/repositorios/repositorio_estandarizacion.dart';
import 'package:maintenance_app/dominio/repositorios/repositorio_ordenes_trabajo.dart';

// Implementaciones en memoria, no se llama a la API real

/// Devuelve el texto en mayúsculas, para distinguirlo del original sin llamar a OpenAI
class RepositorioEstandarizacionFalso implements RepositorioEstandarizacion {
  RepositorioEstandarizacionFalso({this.error, this.advertencias = const []});
  final ErrorDeAplicacion? error;
  final List<String> advertencias;
  String? otIdRecibido;
  String? pasoIdRecibido;

  @override
  Future<DescripcionEstandarizada> estandarizar(String texto, {String? otId, String? pasoId}) async {
    otIdRecibido = otId;
    pasoIdRecibido = pasoId;
    if (error != null) throw error!;
    return DescripcionEstandarizada(texto: texto.toUpperCase(), advertencias: advertencias);
  }
}

const ubicacionTransformador = UbicacionTecnica(
  id: 'ub1',
  sector: 'Planta Norte',
  subsector: 'Subestación A',
  sistema: 'Transformadores',
  subsistema: 'TR-01',
);

const ubicacionAlmacen = UbicacionTecnica(id: 'ub2', sector: 'Almacén');

final cierreEjecutado = CierrePaso(
  id: 'c1',
  fechaHoraNotificacion: DateTime(2026, 10, 5, 11, 30),
  tiempoRealTrabajado: 1.5,
  trabajoFinalizado: true,
  sinTrabajoRealizado: false,
  resultadoTrabajo: 'ejecutado',
  descripcionTrabajoRealizado: 'Se cambió el filtro',
);

/// Crea una OT de ejemplo
OrdenTrabajo crearOt({
  String id = 'ot1',
  String titulo = 'Revisar transformador',
  String estatus = 'asignada',
  String tecnicoId = 't1',
  List<PasoOt>? pasos,
  DateTime? fechaCierre,
  TecnicoDeOt tecnico = const TecnicoDeOt(nombre: 'Luis Quispe Mamani', profesion: 'electrico'),
  List<TecnicoDeOt> tecnicosApoyo = const [],
}) {
  return OrdenTrabajo(
    id: id,
    titulo: titulo,
    tipoDeOrden: 'OE01',
    tecnicoAsignadoId: tecnicoId,
    prioridad: 2,
    estatus: estatus,
    estatusEquipo: false,
    fechaInicPlanif: DateTime(2026, 10, 5, 8),
    fechaFinPlanif: DateTime(2026, 10, 5, 12),
    fechaCierre: fechaCierre,
    ubicacion: ubicacionTransformador,
    tecnico: tecnico,
    tecnicosApoyo: tecnicosApoyo,
    pasos: pasos ??
        const [
          PasoOt(id: 'p1', numeroPaso: null, descripcion: 'Usar EPP', claveControl: 'PMNN'),
          PasoOt(
            id: 'p2',
            numeroPaso: 1,
            descripcion: 'Cambiar filtro',
            claveControl: 'PM01',
            horasPlanificadas: 2,
          ),
        ],
  );
}

class RepositorioOrdenesTrabajoFalso implements RepositorioOrdenesTrabajo {
  RepositorioOrdenesTrabajoFalso({List<OrdenTrabajo>? ots, this.error, this.errorAlCerrar})
      : ots = ots ?? [crearOt()];

  final List<OrdenTrabajo> ots;
  final ErrorDeAplicacion? error;
  final ErrorDeAplicacion? errorAlCerrar;

  DateTime? fechaConsultada;
  String? tituloCreado;
  String? pasoCerrado;
  bool? cierreEjecutado;
  double? horasDelCierre;
  // ids de cierre recibidos, en orden: sirve para comprobar reenvíos de la cola
  final cierresRecibidos = <String>[];
  DateTime? horaDelCierre;
  // se puede cambiar durante el test para simular que vuelve la señal
  ErrorDeAplicacion? errorAlCerrarActual;
  List<String>? apoyoCreado; // los técnicos de apoyo de la última OT creada

  @override
  Future<List<UbicacionTecnica>> listarUbicaciones() async {
    if (error != null) throw error!;
    return const [ubicacionTransformador, ubicacionAlmacen];
  }

  @override
  Future<OrdenTrabajo> crear({
    required String titulo,
    required String tipoDeOrden,
    required String ubicacionTecnicaId,
    required String tecnicoAsignadoId,
    List<String> tecnicosApoyoIds = const [],
    required int prioridad,
    required bool estatusEquipo,
    required DateTime fechaInicPlanif,
    required DateTime fechaFinPlanif,
    required List<PasoNuevo> pasos,
  }) async {
    tituloCreado = titulo;
    apoyoCreado = tecnicosApoyoIds;
    return crearOt(titulo: titulo);
  }

  @override
  Future<OrdenTrabajo> obtenerDetalle(String otId) async {
    if (error != null) throw error!;
    return ots.firstWhere((ot) => ot.id == otId);
  }

  @override
  Future<List<OrdenTrabajo>> listarMisOts({DateTime? fecha}) async {
    if (error != null) throw error!;
    fechaConsultada = fecha;
    return ots;
  }

  @override
  Future<List<OrdenTrabajo>> listarOtsGrupo({DateTime? fecha}) async {
    if (error != null) throw error!;
    fechaConsultada = fecha;
    return ots;
  }

  @override
  Future<OrdenTrabajo> registrarCierre({
    required String cierreId,
    required String otId,
    required String pasoId,
    required bool ejecutado,
    required double tiempoRealTrabajado,
    required String descripcion,
    required DateTime fechaHora,
  }) async {
    final fallo = errorAlCerrarActual ?? errorAlCerrar;
    if (fallo != null) throw fallo;
    cierresRecibidos.add(cierreId);
    horaDelCierre = fechaHora;
    pasoCerrado = pasoId;
    cierreEjecutado = ejecutado;
    horasDelCierre = tiempoRealTrabajado;
    return ots.firstWhere((ot) => ot.id == otId);
  }
}
