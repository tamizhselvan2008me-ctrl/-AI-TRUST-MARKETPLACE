import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

const String apiBase = String.fromEnvironment(
  'VERIFAI_API_URL',
  defaultValue: 'http://10.0.2.2:8000',
);

void main() => runApp(const VerifaiApp());

class VerifaiApp extends StatelessWidget {
  const VerifaiApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'VERIFAI',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF2563EB),
          primary: const Color(0xFF101C35),
          secondary: const Color(0xFF2563EB),
        ),
        useMaterial3: true,
      ),
      home: const VerifaiHomeScreen(),
    );
  }
}

class VerifaiHomeScreen extends StatefulWidget {
  const VerifaiHomeScreen({super.key});

  @override
  State<VerifaiHomeScreen> createState() => _VerifaiHomeScreenState();
}

class _VerifaiHomeScreenState extends State<VerifaiHomeScreen> {
  final TextEditingController _serialCtrl =
      TextEditingController(text: 'SNY-XM5-2026-001');
  String _status = 'Ready to verify';
  String _summary = 'Enter a manufacturer serial number to check against the VERIFAI API.';
  bool _loading = false;

  Future<void> _verifySerial() async {
    setState(() => _loading = true);
    try {
      final res = await http.post(
        Uri.parse('$apiBase/api/verify/serial'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'serial_number': _serialCtrl.text.trim()}),
      );
      final data = jsonDecode(res.body) as Map<String, dynamic>;
      setState(() {
        _status = (data['status'] ?? 'UNVERIFIED').toString();
        _summary = (data['confidence_limitations'] ?? '').toString();
      });
    } catch (e) {
      setState(() {
        _status = 'ERROR';
        _summary = 'Could not reach backend at $apiBase: $e';
      });
    } finally {
      setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        backgroundColor: const Color(0xFF101C35),
        foregroundColor: Colors.white,
        title: const Text('VERIFAI – Verify First'),
      ),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            const Text(
              'Serial Number Verification',
              style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: Color(0xFF101C35)),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: _serialCtrl,
              decoration: const InputDecoration(
                labelText: 'Manufacturer Serial Number',
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 12),
            ElevatedButton.icon(
              onPressed: _loading ? null : _verifySerial,
              icon: const Icon(Icons.verified_user),
              label: Text(_loading ? 'Checking...' : 'Verify Product'),
              style: ElevatedButton.styleFrom(
                backgroundColor: const Color(0xFF2563EB),
                foregroundColor: Colors.white,
                padding: const EdgeInsets.symmetric(vertical: 14),
              ),
            ),
            const SizedBox(height: 20),
            Card(
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Status: $_status', style: const TextStyle(fontWeight: FontWeight.bold)),
                    const SizedBox(height: 8),
                    Text(_summary),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
