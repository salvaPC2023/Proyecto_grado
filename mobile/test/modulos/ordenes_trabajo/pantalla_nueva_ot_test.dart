import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:maintenance_app/presentacion/pantallas/ordenes_trabajo/pantalla_nueva_ot.dart';

import '../../compartido/app_de_prueba.dart';
import '../acceso_roles/repositorios_falsos.dart';
import 'repositorios_falsos.dart';

final campoTitulo = find.widgetWithText(TextField, 'Título (ej. Sobrecalentamiento de transformador)');

Future<void> agregarPaso(WidgetTester tester, {required String descripcion, String? horas}) async {
  await tocar(tester, find.text('Agregar paso de mantenimiento'));
  if (horas == null) await tocar(tester, find.text('PMNN'));
  await tester.enterText(find.widgetWithText(TextField, 'Descripción'), descripcion);
  if (horas != null) {
    await tester.enterText(find.widgetWithText(TextField, 'Horas planificadas'), horas);
  }
  await tocar(tester, find.text('Agregar'));
}

void main() {
  testWidgets('pide el título', (tester) async {
    await montarPantalla(tester, const PantallaNuevaOt(), sesion: perfilSupervisor);

    await tocar(tester, find.text('Crear Orden de Trabajo'));

    expect(find.text('Escribe el título de la orden'), findsOneWidget);
    expect(find.text('Descripción del trabajo'), findsNothing); // la OT ya no lleva descripción general
  });

  testWidgets('pide la ubicación técnica', (tester) async {
    await montarPantalla(tester, const PantallaNuevaOt(), sesion: perfilSupervisor);
    await tester.enterText(campoTitulo, 'Cambiar filtro');

    await tocar(tester, find.text('Crear Orden de Trabajo'));

    expect(find.text('Selecciona una ubicación técnica'), findsOneWidget);
  });

  testWidgets('crea la OT cuando todos los datos están completos', (tester) async {
    final repositorio = RepositorioOrdenesTrabajoFalso();
    await montarPantalla(tester, const PantallaNuevaOt(), sesion: perfilSupervisor, ordenes: repositorio);

    await tester.enterText(campoTitulo, 'Cambiar filtro');
    await tocar(tester, find.text('Toca para elegir entre 2 ubicaciones'));
    await tocar(tester, find.text('TR-01'));
    await tocar(tester, find.byType(DropdownButton<String?>).last); // desplegable de técnicos
    await tocar(tester, find.text('Luis Quispe Mamani (Eléctrico)').last);
    await agregarPaso(tester, descripcion: 'Revisar aceite', horas: '2');
    await tocar(tester, find.text('Crear Orden de Trabajo'));

    expect(repositorio.tituloCreado, 'Cambiar filtro');
    expect(find.text('Pantalla base'), findsOneWidget);
  });

  testWidgets('crea la OT con su cuadrilla: el líder y los técnicos de apoyo', (tester) async {
    // pedido de la segunda institución (29/11/2026)
    final repositorio = RepositorioOrdenesTrabajoFalso();
    await montarPantalla(tester, const PantallaNuevaOt(), sesion: perfilSupervisor, ordenes: repositorio);

    expect(find.text('Primero elige al técnico líder'), findsOneWidget);
    await tester.enterText(campoTitulo, 'Cambio de aceite');
    await tocar(tester, find.text('Toca para elegir entre 2 ubicaciones'));
    await tocar(tester, find.text('TR-01'));
    await tocar(tester, find.byType(DropdownButton<String?>).last);
    await tocar(tester, find.text('Luis Quispe Mamani (Eléctrico)').last);
    // el líder no aparece entre los de apoyo, ni los técnicos inactivos
    expect(find.widgetWithText(FilterChip, 'Luis Quispe Mamani (Eléctrico)'), findsNothing);
    expect(find.widgetWithText(FilterChip, 'Pedro Soliz (Eléctrico)'), findsNothing);
    final marco = find.widgetWithText(FilterChip, 'Marco Rojas (Mecánico)');
    await tester.ensureVisible(marco);
    await tocar(tester, marco);
    expect(find.textContaining('CUADRILLA DE 2 DE 4'), findsOneWidget);
    await agregarPaso(tester, descripcion: 'Drenar el aceite', horas: '2');
    await tocar(tester, find.text('Crear Orden de Trabajo'));

    expect(repositorio.apoyoCreado, ['t2']);
  });

  testWidgets('el paso PM01 necesita descripción y horas', (tester) async {
    await montarPantalla(tester, const PantallaNuevaOt(), sesion: perfilSupervisor);

    await tocar(tester, find.text('Agregar paso de mantenimiento'));
    await tocar(tester, find.text('Agregar'));
    expect(find.text('Escribe la descripción del paso'), findsOneWidget);

    await tester.enterText(find.widgetWithText(TextField, 'Descripción'), 'Revisar aceite');
    await tocar(tester, find.text('Agregar'));
    expect(find.text('Los pasos PM01 requieren horas mayores a 0'), findsOneWidget);
  });
}
