import sys, time, json, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "code"))
os.chdir(os.path.join(os.path.dirname(__file__), "code"))
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music
spec = json.load(open(sys.argv[1]))
t = time.time()
dit = AceStepHandler()
print(dit.initialize_service(project_root=os.getcwd(), config_path="acestep-v15-turbo", device="cpu",
      use_flash_attention=False, compile_model=False, offload_to_cpu=False, offload_dit_to_cpu=False))
print("init", round(time.time()-t)); t = time.time()
p = GenerationParams(caption=spec["caption"], lyrics="[Instrumental]", instrumental=True, bpm=spec["bpm"],
      keyscale=spec["key"], timesignature="4", vocal_language="unknown", duration=spec["duration"],
      inference_steps=spec.get("steps", 8), seed=spec["seed"], thinking=False)
c = GenerationConfig(batch_size=1, use_random_seed=False, seeds=[spec["seed"]], audio_format="wav")
r = generate_music(dit, LLMHandler(), p, c, save_dir=sys.argv[2])
print("gen", round(time.time()-t), r.success, r.error, [a.get("path") for a in r.audios])
