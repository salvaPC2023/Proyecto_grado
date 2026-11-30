import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:maintenance_app/dominio/errores.dart';
import 'package:maintenance_app/dominio/modelos/orden_trabajo.dart';
import 'package:maintenance_app/presentacion/pantallas/ordenes_trabajo/pantalla_detalle_ot.dart';

import '../../compartido/almacen_falso.dart';
import '../../compartido/app_de_prueba.dart';
import '../acceso_roles/repositorios_falsos.dart';
import 'repositorios_falsos.dart';

void main() {
  testWidgets('muestra los datos y los pasos de la OT', (tester) async {
    await montarPantalla(tester, const PantallaDetalleOt(otId: 'ot1'), sesion: perfilTecnico);

    expect(find.text('Revisar transformador'), findsOneWidget);
    expect(find.text('Planta Norte / Subestación A / Transformadores / TR-01'), findsOneWidget);
    expect(find.text('0 / 1'), findsOneWidget);
    expect(find.text('1 paso PM01 pendiente'), findsOneWidget);
    expect(find.text('Informativo'), findsOneWidget);
  });

  testWidgets('el técnico abre el formulario de cierre', (tester) async {
    await montarPantalla(tester, const PantallaDetalleOt(otId: 'ot1'), sesion: perfilTecnico);

    await tocar(tester, find.text('Registrar cierre'));

    expect(find.text('RESULTADO DEL TRABAJO'), findsOneWidget);
  });

  testWidgets('al registrar el cierre vuelve al detalle y lo confirma', (tester) async {
    await montarPantalla(tester, const PantallaDetalleOt(otId: 'ot1'), sesion: perfilTecnico);

    await tocar(tester, find.text('Registrar cierre'));
    await tester.enterText(find.byType(TextField).at(0), '2');
    await tester.enterText(find.byType(TextField).at(1), 'Se cambió el filtro');
    await tocar(tester, find.widgetWithText(FilledButton, 'Estandarizar y revisar'));
    await tocar(tester, find.widgetWithText(FilledButton, 'Registrar cierre'));

    expect(find.text('Cierre registrado'), findsOneWidget);
    expect(find.text('Detalle de OT'), findsOneWidget);
  });

  testWidgets('el supervisor no puede registrar cierres', (tester) async {
    await montarPantalla(tester, const PantallaDetalleOt(otId: 'ot1'), sesion: perfilSupervisor);

    expect(find.text('Registrar cierre'), findsNothing);
  });

  testWidgets('muestra el cierre de los pasos terminados', (tester) async {
    final otCerrada = crearOt(
      estatus: 'cerrada',
      fechaCierre: DateTime(2026, 10, 5, 12),
      pasos: [
        PasoOt(
          id: 'p1',
          numeroPaso: 1,
          descripcion: 'Cambiar filtro',
          claveControl: 'PM01',
          horasPlanificadas: 2,
          cierre: cierreEjecutado,
        ),
      ],
    );
    await montarPantalla(tester, const PantallaDetalleOt(otId: 'ot1'),
        sesion: perfilTecnico, ordenes: RepositorioOrdenesTrabajoFalso(ots: [otCerrada]));

    expect(find.text('Todos los pasos PM01 están cerrados'), findsOneWidget);
    expect(find.text('Se cambió el filtro'), findsOneWidget);
    expect(find.text('Cerrada el: '), findsOneWidget);
  });

  testWidgets('muestra el técnico y su ocupación en el cuadro de coordinación', (tester) async {
    // prueba con usuarios del 23/10/2026: el supervisor pidió separar estos datos del encabezado
    await montarPantalla(tester, const PantallaDetalleOt(otId: 'ot1'), sesion: perfilSupervisor);

    expect(find.text('Coordinación'), findsOneWidget);
    expect(find.text('Luis Quispe Mamani (Eléctrico)'), findsOneWidget);
    expect(find.text('Detenido para intervención'), findsOneWidget);
  });

  group('cuadrilla (segunda institución, 29/11/2026)', () {
    const lider = TecnicoDeOt(nombre: 'Carlos Mamani Quispe', profesion: 'mecanico', id: 't9', usuarioId: 'u9');
    const apoyo = TecnicoDeOt(nombre: 'Luis Quispe Mamani', profesion: 'electrico', id: 't2', usuarioId: 'u2');

    testWidgets('muestra al líder y a los técnicos de apoyo', (tester) async {
      await montarPantalla(tester, const PantallaDetalleOt(otId: 'ot1'),
          sesion: perfilSupervisor,
          ordenes: RepositorioOrdenesTrabajoFalso(ots: [crearOt(tecnico: lider, tecnicosApoyo: [apoyo])]));

      expect(find.text('Carlos Mamani Quispe (Mecánico)'), findsOneWidget);
      expect(find.text('Luis Quispe Mamani (Eléctrico)'), findsOneWidget);
      expect(find.text('Apoyo: '), findsOneWidget);
    });

    testWidgets('un técnico de apoyo ve la OT pero no puede cerrar pasos', (tester) async {
      await montarPantalla(tester, const PantallaDetalleOt(otId: 'ot1'),
          sesion: perfilTecnico, // usuario u2, de apoyo
          ordenes: RepositorioOrdenesTrabajoFalso(ots: [crearOt(tecnico: lider, tecnicosApoyo: [apoyo])]));

      expect(find.text('Cambiar filtro'), findsOneWidget);
      expect(find.text('Registrar cierre'), findsNothing);
      expect(find.textContaining('Eres técnico de apoyo en esta OT'), findsOneWidget);
    });

    testWidgets('el líder sí puede cerrar pasos', (tester) async {
      const liderConectado = TecnicoDeOt(nombre: 'Luis Quispe Mamani', profesion: 'electrico', id: 't2', usuarioId: 'u2');
      await montarPantalla(tester, const PantallaDetalleOt(otId: 'ot1'),
          sesion: perfilTecnico,
          ordenes: RepositorioOrdenesTrabajoFalso(ots: [crearOt(tecnico: liderConectado, tecnicosApoyo: [lider])]));

      expect(find.text('Registrar cierre'), findsOneWidget);
      expect(find.textContaining('Eres técnico de apoyo'), findsNothing);
    });
  });

  testWidgets('la estandarización recibe la OT y el paso y muestra las incoherencias', (tester) async {
    // pedido de la segunda institución: el modelo revisa la descripción con el contexto de la OT
    final estandarizacion = RepositorioEstandarizacionFalso(
      advertencias: ['El agua no corresponde a un cambio de aceite'],
    );
    await montarPantalla(tester, const PantallaDetalleOt(otId: 'ot1'),
        sesion: perfilTecnico, estandarizacion: estandarizacion);

    await tocar(tester, find.text('Registrar cierre'));
    await tester.enterText(find.byType(TextField).at(0), '2');
    await tester.enterText(find.byType(TextField).at(1), 'se uso 500 litros de agua');
    await tocar(tester, find.widgetWithText(FilledButton, 'Estandarizar y revisar'));

    expect(estandarizacion.otIdRecibido, 'ot1');
    expect(estandarizacion.pasoIdRecibido, 'p2');
    expect(find.text('Revisa tu descripción: no parece relacionada o coherente con la tarea de la OT'), findsOneWidget);
    expect(find.text('• El agua no corresponde a un cambio de aceite'), findsOneWidget);
    // no bloquea: el técnico puede registrar el cierre igual
    expect(find.widgetWithText(FilledButton, 'Registrar cierre'), findsOneWidget);
  });

  testWidgets('los pasos de seguridad no llevan número y los del supervisor empiezan en 1', (tester) async {
    await montarPantalla(tester, const PantallaDetalleOt(otId: 'ot1'), sesion: perfilTecnico);

    expect(find.byIcon(Icons.health_and_safety_outlined), findsOneWidget); // el paso de seguridad
    expect(find.text('1'), findsOneWidget); // el paso PM01 del supervisor
  });

  testWidgets('muestra el error del servidor', (tester) async {
    await montarPantalla(tester, const PantallaDetalleOt(otId: 'ot1'),
        sesion: perfilTecnico,
        ordenes: RepositorioOrdenesTrabajoFalso(error: const ErrorDeAplicacion('Sin conexión')));

    expect(find.text('Sin conexión'), findsOneWidget);
  });

  group('sin conexión', () {
    testWidgets('el cierre se guarda con el texto original y el paso queda pendiente de envío', (tester) async {
      final cola = RepositorioColaCierresEnMemoria();
      await montarPantalla(
        tester,
        const PantallaDetalleOt(otId: 'ot1'),
        sesion: perfilTecnico,
        cola: cola,
        ordenes: RepositorioOrdenesTrabajoFalso(errorAlCerrar: const ErrorSinConexion()),
        estandarizacion: RepositorioEstandarizacionFalso(error: const ErrorSinConexion()),
      );

      await tocar(tester, find.text('Registrar cierre'));
      await tester.enterText(find.byType(TextField).at(0), '2');
      await tester.enterText(find.byType(TextField).at(1), 'Se cambió el filtro');
      await tocar(tester, find.widgetWithText(FilledButton, 'Estandarizar y revisar'));

      expect(find.textContaining('Sin conexión a internet: no se puede estandarizar ahora'), findsOneWidget);
      await tocar(tester, find.text('Continuar con el texto original'));
      expect(find.text('Sin conexión: el cierre se guardará en el celular y se enviará solo cuando vuelva la señal.'), findsOneWidget);
      await tocar(tester, find.widgetWithText(FilledButton, 'Registrar cierre'));

      expect(find.text('Cierre guardado en el celular. Se enviará cuando vuelva la señal.'), findsOneWidget);
      expect(find.text('Pendiente de envío'), findsOneWidget);
      expect(find.widgetWithText(FilledButton, 'Registrar cierre'), findsNothing); // no se puede cerrar dos veces
      expect(cola.cierres.single.descripcion, 'Se cambió el filtro'); // el texto tal como lo escribió
    });
  });
}
