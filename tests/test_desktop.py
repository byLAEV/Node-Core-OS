import os,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ENV={**os.environ,"PYTHONPATH":str(ROOT/"src")}
class DesktopTests(unittest.TestCase):
 def test_help_includes_desktop(self):
  r=subprocess.run([sys.executable,"-m","node_core_os","--help"],capture_output=True,text=True,env=ENV)
  self.assertEqual(r.returncode,0,r.stderr);self.assertIn("desktop",r.stdout)
 def test_init_preserves_existing_files(self):
  with tempfile.TemporaryDirectory() as h:
   env={**ENV,"NODE_CORE_DATA_DIR":str(Path(h)/"data")}
   subprocess.run([sys.executable,"-m","node_core_os","init"],check=True,env=env,capture_output=True)
   marker=Path(h)/"data/storage/keep.txt";marker.write_text("preserve")
   subprocess.run([sys.executable,"-m","node_core_os","init"],check=True,env=env,capture_output=True)
   self.assertEqual(marker.read_text(),"preserve")
 def test_kubo_init_refuses_nonempty_unknown_repo(self):
  with tempfile.TemporaryDirectory() as h:
   repo=Path(h)/"repo";repo.mkdir();(repo/"valuable").write_text("keep")
   from node_core_os.kubo import KuboManager,KuboError
   with self.assertRaises(KuboError):KuboManager("missing-ipfs",repo,"http://127.0.0.1:5001").initialize()
   self.assertEqual((repo/"valuable").read_text(),"keep")
 def test_cid_validation_rejects_malformed_values(self):
  from node_core_os.kubo import KuboManager
  for value in ("", "not-a-cid", "../etc/passwd", "bBAD!CID"):
   with self.assertRaises(ValueError):KuboManager._validate_cid(value)
 def test_kubo_api_rejects_non_loopback_host(self):
  from node_core_os.kubo import KuboManager
  with tempfile.TemporaryDirectory() as h:
   with self.assertRaises(ValueError):KuboManager("ipfs",Path(h)/"repo","http://0.0.0.0:5001")
   with self.assertRaises(ValueError):KuboManager("ipfs",Path(h)/"repo","https://example.com:5001")
   KuboManager("ipfs",Path(h)/"repo","http://127.0.0.1:5001")
 def test_missing_kubo_is_reported(self):
  with tempfile.TemporaryDirectory() as h:
   from node_core_os.kubo import KuboManager
   self.assertFalse(KuboManager("missing-ipfs",Path(h)/"repo","http://127.0.0.1:5001").status().installed)
if __name__=="__main__":unittest.main()
