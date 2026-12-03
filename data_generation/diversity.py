from .llm_interface import ModelManager,fewshot
import json
from pathlib import Path
from .promptReader import promptreader as prompts
import wonderwords
class DiversityMaker:
    def __init__(self):
        self.algorithm=elementmult
    def generate_prefix(self):
        prefix=""
        prefix+=self.algorithm.prefix()
        return prefix
    def generate_suffix(self):
        suffix=""
        suffix+=self.algorithm.suffix()
        return suffix
    def gonext(self,problem):
        return self.algorithm.gonext(problem)
class ElementsMultiplier:
    def __init__(self):
        self.elements_savefile=Path("data_generation/settings/elements")
        self.elements=self.elements_read()
        self.iter=0
        #setting
        self.pb_periter=3
        self.random_word_perproblem=5

        self.max_iter=self._maxIterCalc()
        self.pblist=ProblemLister()

    def parse_statement(self,s):
        s=s.split(":")
        if len(s)!=2:
            return None,None
        keyword=s[0].replace(" ","")
        options=s[1].split(",")
        for option in options:
            option=option.replace(" ","")
        return keyword,options
    def parse(self,lines:list):
        res={}
        for i in lines:
            valid=i.split("#")[0]
            keyword,option=self.parse_statement(valid)
            if keyword is not None:
                res[keyword]=option
        return res
    def elements_read(self):
        lines=self.elements_savefile.read_text(encoding="utf-8").split("\n")
        return self.parse(lines)
    def getSettingByIter(self) -> dict:
        index=self.iter//self.pb_periter
        setting={}
        for keyword,options in self.elements.items():
            mod=len(options)
            setting[keyword]=options[index%mod]
            index//=mod
        return setting
    def _maxIterCalc(self):
        res=1
        for keyword,options in self.elements.items():
            res*=len(options)
        return res*self.pb_periter
    def _get_random_words(self,count:int):
        r=wonderwords.RandomWord()
        res=[]
        for _ in range(count):
            res.append(r.word())
        return res

    def prefix(self):
        setting=self.getSettingByIter()
        res=""

        res+=self.pblist.prefix()
        res+="you have to generate the problem according to these requirement:\n"
        for keyword,option in setting.items():
            res+=keyword+" : "+option+"\n"
        res+="Your problem must include the following words:"
        res+=str(self._get_random_words(self.random_word_perproblem))
        res+="you don't need to bold, italicize, quote, or otherwise highlight them."
        return res
    def gonext(self,problem):
        self.pblist.add(problem)
        self.iter+=1
        if self.iter % self.pb_periter == 0:
            self.pblist.reset()
    def suffix(self):
        return ""
class DocumentBase:
    def __init__(self):
        self.grammar=Path("CodeGen/ConfigPrompts/patched_seperated").read_text(encoding="utf-8").split("\n")
        self.index=0
        self.ITERPERGRAMMER=10

    def prefix(self):
        res=""
        res+="Create a question that tests the following rule as thoroughly as possible:\n"
        res+=self.grammar[self.index]
        return res
    def suffix(self):
        res=""
        res+=prompts.get("constraint_generator")
        return res
        
    def gonext(self,problem):
        self.index+=1
        if self.index//self.ITERPERGRAMMER >= len(self.grammar):
            return "end"
        return "continue"
class ProblemLister:
    def __init__(self):
        #setting
        self.savefile=Path("data_generation/problemlist.txt")
        #var
        self.problemlist=[]
        if self.savefile.exists():
            self.read()
    def write(self):
        with open(self.savefile,"w+",encoding="utf-8") as fp:
            json.dump(self.problemlist,fp)
    def read(self):
        with open(self.savefile,"r",encoding="utf-8") as fp:
            self.problemlist=json.load(fp)
    def add(self,problem:str):
        problem="please summarize this problem in a few of words.\n\n"+problem
        problem=ModelManager().send(problem)
        self.problemlist.append(problem)
        self.write()
    def reset(self):
        self.problemlist=[]
        self.write()
    def prefix(self):
        if self.problemlist==[]:
            return ""
        return "do not generate a similar problem in this list: "+str(self.problemlist)+"\n\n\n"
    def suffix(self):
        return ""
    def gonext(self,problem):
        self.add(problem)
        self.write()
        return "continue"


elementmult=ElementsMultiplier()
problemlister=ProblemLister()
documentbase=DocumentBase()
diversity_maker=DiversityMaker()

if __name__ == "__main__":
    print(elementmult.get_random_words(5))
    
