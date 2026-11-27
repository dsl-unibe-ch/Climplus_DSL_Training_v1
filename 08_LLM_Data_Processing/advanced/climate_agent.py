import argparse
import os
from pathlib import Path
from dotenv import load_dotenv
from smolagents import OpenAIServerModel, ToolCallingAgent, tool
import tools

load_dotenv(Path(__file__).with_name('.env'))
DEFAULT_TASK = '''Compare Bern and Lugano in 2022 and 2023. Discover available data, download daily observations, inspect them, calculate hot days and annual precipitation for each station/year, plot both indicators, and save a short report. Explain any failed or incomplete calculations. Do not infer long-term climate trends from two years.'''
INFERENCE_SERVER_API_KEY  = os.environ["INFERENCE_SERVER_API_KEY"]
INFERENCE_SERVER_URL = os.environ["INFERENCE_SERVER_URL"]
AGENT_MODEL = "gpt-oss-120b"  

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('task', nargs='?', default=DEFAULT_TASK)
    args = parser.parse_args()
    # Fresh numerical output so earlier runs cannot contaminate this run.
    for name in ('results.csv', 'report.md', 'hot_days.png', 'precipitation.png', 'mean_temperature.png'):
        (tools.OUTPUT / name).unlink(missing_ok=True)
    model = OpenAIServerModel(model_id=AGENT_MODEL, api_base=INFERENCE_SERVER_URL, api_key=INFERENCE_SERVER_API_KEY)
    agent = ToolCallingAgent(model=model, 
                             tools=[tool(fn) for fn in [tools.discover_data, 
                                                                     tools.download_station_history, 
                                                                     tools.inspect_data, 
                                                                     tools.annual_indicator,
                                                                     tools.plot_results, 
                                                                     tools.netcdf_summary, 
                                                                     tools.save_report, 
                                                                     tools.get_station_year,
                                                                     tools.save_result,
                                                                     
                                                                     ]], 
                            max_steps=25, 
                            verbosity_level=2)
    result = agent.run(args.task + '\nUse only tool results for numeric claims. Never invent missing results. If a tool fails, explain the error; do not repeatedly retry the same input. Cite MeteoSwiss asset URLs and distinguish local NetCDF files. Save report even if partially unsuccessful.')
    print(result)

if __name__ == '__main__':
    main()
