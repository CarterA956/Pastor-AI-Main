import 'package:flutter/material.dart';
import 'dart:async';
import 'dart:convert'; // Required for jsonEncode/jsonDecode
import 'package:http/http.dart' as http; // Required for network requests

void main() => runApp(const MaterialApp(home: SimpleChat()));

class SimpleChat extends StatefulWidget {
  const SimpleChat({super.key});

  @override
  State<SimpleChat> createState() => _SimpleChatState();
}

class _SimpleChatState extends State<SimpleChat> {
  final TextEditingController _controller = TextEditingController();
  
  final List<String> _messages = [
    "AI: Hello! How can I help you today?"
  ];
  
  String conversationTitle = "New Conversation";
  bool isLoading = false;

  // This replaces fakeAskAI with the real Django connection
  Future<void> askAI(String userPrompt) async {
    setState(() {
      _messages.add("You: $userPrompt");
      isLoading = true;
    });

    try {
      // 10.0.2.2 is for Android Emulator; Use your Local IP for real devices
      final response = await http.post(
        Uri.parse('http://127.0.0.1:8000/api/chat/'),
        headers: {"Content-Type": "application/json"},
        body: jsonEncode({"prompt": userPrompt}),
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() {
          // 'answer' matches the key we set in the Django Response
          _messages.add("AI: ${data['answer']}"); 
          conversationTitle = "Topic: ${userPrompt.split(' ').first}";
        });
      } else {
        setState(() => _messages.add("AI: Server error. Code: ${response.statusCode}"));
      }
    } catch (e) {
      setState(() => _messages.add("AI: Connection failed. Is Django running?"));
      print("Error: $e");
    } finally {
      setState(() => isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Don Nordins AI'), backgroundColor: Colors.orange),
      body: Column(
        children: [
          // Loading Indicator
          if (isLoading) const LinearProgressIndicator(color: Colors.orange),

          // TOP: Title
          Padding(
            padding: const EdgeInsets.all(10),
            child: Text(
              conversationTitle,
              style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
            ),
          ),

          // MIDDLE: The Scrolling Chat History
          Expanded(
            child: Container(
              margin: const EdgeInsets.symmetric(horizontal: 10),
              decoration: BoxDecoration(
                color: Colors.grey[50],
                border: Border.all(color: Colors.grey.shade300),
              ),
              child: ListView.builder(
                padding: const EdgeInsets.all(10),
                itemCount: _messages.length,
                itemBuilder: (context, index) {
                  bool isAI = _messages[index].startsWith("AI:");
                  return Padding(
                    padding: const EdgeInsets.symmetric(vertical: 5),
                    child: Text(
                      _messages[index],
                      style: TextStyle(
                        fontSize: 16,
                        fontWeight: isAI ? FontWeight.w500 : FontWeight.normal,
                        color: isAI ? Colors.blue[900] : Colors.black,
                      ),
                    ),
                  );
                },
              ),
            ),
          ),

          // BOTTOM: Input
          Padding(
            padding: const EdgeInsets.all(20),
            child: TextField(
              controller: _controller,
              enabled: !isLoading, // Disable input while AI is thinking
              decoration: InputDecoration(
                border: const OutlineInputBorder(),
                hintText: 'Type message...',
                suffixIcon: IconButton(
                  icon: const Icon(Icons.send),
                  onPressed: () {
                    if (_controller.text.isNotEmpty && !isLoading) {
                      // UPDATED: Calls the real askAI function
                      askAI(_controller.text);
                      _controller.clear();
                    }
                  },
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}