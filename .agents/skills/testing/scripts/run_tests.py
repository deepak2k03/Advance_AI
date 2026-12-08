import os
import sys
import json
import tempfile
import unittest
import numpy as np

# Ensure workspace root and Simple_AI_Assistant are on sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
ASSISTANT_DIR = os.path.join(PROJECT_ROOT, "Simple_AI_Assistant")
if ASSISTANT_DIR not in sys.path:
    sys.path.insert(0, ASSISTANT_DIR)

class TestAssistantCore(unittest.TestCase):

    def test_01_cosine_similarity(self):
        """Test vector similarity calculations in rag.py"""
        from rag import cosine_similarity
        vec_a = [1.0, 0.0, 0.0]
        vec_b = [1.0, 0.0, 0.0]
        vec_c = [0.0, 1.0, 0.0]
        
        # Identical vectors should have similarity 1.0
        self.assertAlmostEqual(cosine_similarity(vec_a, vec_b), 1.0, places=5)
        # Orthogonal vectors should have similarity 0.0
        self.assertAlmostEqual(cosine_similarity(vec_a, vec_c), 0.0, places=5)

    def test_02_memory_atomic_save_and_load(self):
        """Test chat persistence, atomic writes, and load resilience in memory.py"""
        from memory import save_chat, load_chat
        
        with tempfile.TemporaryDirectory() as tmp_dir:
            orig_folder = os.environ.get("CHAT_FOLDER")
            try:
                import memory
                memory.CHAT_FOLDER = tmp_dir

                messages = [
                    {"role": "user", "content": "Hello test query"},
                    {"role": "assistant", "content": "Hello response"}
                ]
                
                # Save chat
                saved_path = save_chat(None, messages)
                self.assertTrue(os.path.exists(saved_path))
                
                # Load chat
                loaded = load_chat(saved_path)
                self.assertIsNotNone(loaded)
                self.assertEqual(loaded["title"], "Hello test query")
                self.assertEqual(len(loaded["messages"]), 2)
                
                # Test corrupted file resilience
                corrupt_path = os.path.join(tmp_dir, "corrupt.json")
                with open(corrupt_path, "w") as f:
                    f.write("{ invalid json")
                self.assertIsNone(load_chat(corrupt_path))
            finally:
                if orig_folder:
                    os.environ["CHAT_FOLDER"] = orig_folder

    def test_03_tools_execution(self):
        """Test registered tools and run_tool execution wrapper in tools.py"""
        from tools import get_current_time, get_user_city, run_tool
        from types import SimpleNamespace
        
        time_str = get_current_time()
        self.assertIsInstance(time_str, str)
        self.assertGreater(len(time_str), 10)
        
        city = get_user_city()
        self.assertEqual(city, "Noida")
        
        # Test run_tool dispatcher with valid tool
        tool_call = SimpleNamespace(
            id="call_test_1",
            function=SimpleNamespace(name="get_current_time", arguments="{}")
        )
        result = run_tool(tool_call)
        self.assertIsInstance(result, str)
        self.assertFalse(result.startswith("Error while running"))
        
        # Test run_tool with invalid tool name
        bad_tool = SimpleNamespace(
            id="call_bad",
            function=SimpleNamespace(name="non_existent_tool", arguments="{}")
        )
        bad_result = run_tool(bad_tool)
        self.assertTrue(bad_result.startswith("Error while running"))

    def test_04_tools_schema_validity(self):
        """Validate OpenAI tool schemas in tools.py"""
        from tools import TOOLS
        self.assertIsInstance(TOOLS, list)
        self.assertGreaterEqual(len(TOOLS), 4)
        for t in TOOLS:
            self.assertEqual(t.get("type"), "function")
            func = t.get("function", {})
            self.assertIn("name", func)
            self.assertIn("description", func)
            self.assertIn("parameters", func)

    def test_05_rag_chunks_loaded(self):
        """Verify vector store chunks in rag.py"""
        import rag
        self.assertIsNotNone(rag.chunks)
        self.assertGreater(len(rag.chunks), 0)
        chunk = rag.chunks[0]
        self.assertIn("source", chunk)
        self.assertIn("text", chunk)
        self.assertIn("vector", chunk)

    def test_06_py_compile_interfaces(self):
        """Ensure app.py, chat_engine.py, and simple_ai_assistant.py compile cleanly"""
        import py_compile
        app_file = os.path.join(ASSISTANT_DIR, "app.py")
        engine_file = os.path.join(ASSISTANT_DIR, "chat_engine.py")
        cli_file = os.path.join(ASSISTANT_DIR, "simple_ai_assistant.py")
        
        py_compile.compile(app_file, doraise=True)
        py_compile.compile(engine_file, doraise=True)
        py_compile.compile(cli_file, doraise=True)

if __name__ == "__main__":
    print("\n" + "="*60)
    print(" 🚀 RUNNING SIMPLE AI ASSISTANT TEST SUITE")
    print("="*60 + "\n")
    unittest.main(verbosity=2)
