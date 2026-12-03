from data_generation.generate import ProblemGenerator,ProblemEvaluator,SandSolver
import subprocess as sp
import time
import os
from llmhacker.WebsiteHacker import ExplorerException
from .diversity import diversity_maker
import logging
class DatesetGenerator:
    def __init__(self):
        #setting
        self.include_cornercase=True

        self.problem_dir="data_generation/tmp"
        self.output_dir="data_generation/dataset/"
        self.testcase_cnt=0

        self.directory_init()
    def directory_init(self):
        if not os.path.exists(self.output_dir):
            os.mkdir(self.output_dir)
            return
        for dir in os.listdir(self.output_dir):
            try:
                count=int(dir)
            except:
                continue
            self.testcase_cnt=max(self.testcase_cnt,count+1)
        return
    def copy_testcase(self):
        patience=5
        while True:
            if patience==0:
                raise Exception("Failed to do some file operation")
            result=sp.run(["cp","-r",self.problem_dir,self.output_dir+str(self.testcase_cnt+1)])
            if result.returncode==0:
                self.testcase_cnt+=1
                break
            time.sleep(0.1)
            patience-=1
    def main_debug(self):
        pg=ProblemGenerator(self.include_cornercase)
        problem=pg.main()
        pe=ProblemEvaluator(problem)
        if not pe.main():
            return
        ss=SandSolver(problem)
        status,message=ss.main()
        if not status:
            return
        isEnd=diversity_maker.gonext(problem.problem)
            
        self.copy_testcase()
        print("problem generated id: "+str(self.testcase_cnt))
        if isEnd=="end":
            return "end"
            
    def main(self):
        while True:
            try:
                if self.main_debug()=="end":
                    break
            except ExplorerException:
                print("chrome has bug!!! token might be used up!")
                return
            except Exception:
                logging.exception("bug!!!")
                continue
    def debug(self):
        ss=SandSolver()
        status,message=ss.main()
        if not status:
            return
        self.copy_testcase()
        print("problem generated id: "+str(self.testcase_cnt))

if __name__ =="__main__":
    dg=DatesetGenerator()
    dg.main()
