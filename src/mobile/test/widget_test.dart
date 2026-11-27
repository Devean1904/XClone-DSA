import 'package:flutter_test/flutter_test.dart';

import 'package:xclone_dsa/main.dart';
import 'package:xclone_dsa/api/api_client.dart';

void main() {
  testWidgets('app builds and shows auth screen when logged out',
      (WidgetTester tester) async {
    await tester.pumpWidget(XCloneApp(api: ApiClient()));
    await tester.pumpAndSettle();
    expect(find.text('XClone-DSA'), findsOneWidget);
    expect(find.text('Log in'), findsOneWidget);
  });
}
