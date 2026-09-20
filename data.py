SUBJECTS = {
    "Programming": ["C", "C++", "Java", "Python", "JavaScript"],
    "Core CSE": ["DSA", "OOP", "DBMS", "SQL", "Operating Systems", "Computer Networks", "Computer Architecture", "Software Engineering", "Compiler Design"],
    "AI & Data": ["Artificial Intelligence", "Machine Learning", "Deep Learning", "Data Science", "Data Analytics", "NLP", "Computer Vision", "Generative AI"],
    "Development": ["HTML", "CSS", "React", "Node.js", "Django", "Flask", "Web Development", "Mobile Development"],
    "Industry": ["Git", "GitHub", "Cloud Computing", "AWS", "Azure", "Docker", "DevOps", "Cybersecurity", "Blockchain"]
}
TOPICS = [x for group in SUBJECTS.values() for x in group]
FALLBACK_MCQ = {
 "Python":[
  ("Which keyword defines a function in Python?",["func","def","function","define"],"B","def is the Python keyword used to define a function."),
  ("Which data type is immutable?",["List","Set","Dictionary","Tuple"],"D","Tuples are immutable sequences."),
  ("What does len([10,20,30]) return?",["2","3","4","Error"],"B","The list contains three elements."),
  ("Which symbol starts a Python comment?",["//","#","--","/*"],"B","Python uses # for single-line comments."),
  ("Which collection stores key-value pairs?",["List","Tuple","Dictionary","Set"],"C","A dictionary stores key-value pairs.")],
 "C":[
  ("Which symbol terminates a C statement?",[":",";",".",","],"B","A semicolon terminates a C statement."),
  ("Which header provides printf()?",["stdlib.h","string.h","stdio.h","math.h"],"C","printf is declared in stdio.h."),
  ("Which operator dereferences a pointer?",["&","*","%","->"],"B","* dereferences a pointer."),
  ("Array indexing in C starts at?",["0","1","-1","Depends"],"A","The first array element has index 0."),
  ("Which loop executes its body at least once?",["for","while","do-while","foreach"],"C","do-while checks its condition after the body.")],
 "Java":[
  ("Which keyword is used to inherit a class?",["this","super","extends","implements"],"C","extends establishes class inheritance."),
  ("Which method is the usual Java entry point?",["start()","main()","run()","init()"],"B","Java applications normally begin at main()."),
  ("Which is not a primitive type?",["int","boolean","String","double"],"C","String is a class, not a primitive type."),
  ("Which keyword prevents method overriding?",["static","final","private","const"],"B","A final method cannot be overridden."),
  ("Which collection does not allow duplicate elements?",["List","Set","Queue","ArrayList"],"B","Set collections do not allow duplicate elements.")],
 "DBMS":[
  ("Which normal form removes partial dependency?",["1NF","2NF","3NF","BCNF"],"B","2NF removes partial dependency on a composite key."),
  ("Which command removes a table definition?",["DELETE","DROP","REMOVE","CLEAR"],"B","DROP removes the table object."),
  ("Which key uniquely identifies a row?",["Foreign key","Primary key","Candidate value","Index"],"B","A primary key uniquely identifies rows."),
  ("Which SQL clause filters grouped rows?",["WHERE","HAVING","ORDER BY","GROUP BY"],"B","HAVING filters groups after grouping."),
  ("A foreign key mainly enforces?",["Formatting","Referential integrity","Sorting","Encryption"],"B","Foreign keys maintain referential integrity.")],
 "Computer Networks":[
  ("Which protocol is connection-oriented?",["UDP","IP","TCP","ARP"],"C","TCP establishes a connection before reliable transfer."),
  ("Which device forwards packets between networks?",["Hub","Switch","Router","Repeater"],"C","Routers forward packets between networks."),
  ("Which layer uses IP addressing in OSI?",["Physical","Data Link","Network","Application"],"C","IP operates at the Network layer."),
  ("Which protocol resolves a domain name to an IP address?",["FTP","DNS","SMTP","SSH"],"B","DNS resolves domain names."),
  ("Which device primarily forwards frames using MAC addresses?",["Router","Switch","Modem","Repeater"],"B","A switch forwards Ethernet frames using MAC addresses.")],
 "Operating Systems":[
  ("Which is a necessary condition for deadlock?",["Preemption","Circular wait","Compilation","Paging"],"B","Circular wait is one of the four Coffman conditions."),
  ("Which scheduling algorithm uses a time quantum?",["FCFS","Round Robin","SJF","Priority only"],"B","Round Robin uses a fixed time quantum."),
  ("Virtual memory commonly uses?",["Paging","Compiling","Hashing only","Sorting"],"A","Paging is a common virtual-memory technique."),
  ("A process in the ready queue is?",["Waiting for CPU","Finished","Blocked on I/O","Terminated"],"A","It is ready to run and waiting for CPU allocation."),
  ("Which structure stores page mappings?",["Page table","Stack","Heap","PCB only"],"A","The page table maps virtual pages to physical frames.")]
}


APTITUDE_BANK=[
{'question':'A train travels 120 km in 2 hours. What is its average speed?','options':{'A':'40 km/h','B':'50 km/h','C':'60 km/h','D':'80 km/h'},'answer':'C','explanation':'120/2 = 60 km/h.'},
{'question':'If 20% of a number is 50, what is the number?','options':{'A':'200','B':'250','C':'300','D':'400'},'answer':'B','explanation':'50 / 0.20 = 250.'},
{'question':'Find the next number: 2, 6, 12, 20, 30, ?','options':{'A':'36','B':'40','C':'42','D':'44'},'answer':'C','explanation':'Differences increase by 2: 4,6,8,10,12.'},
{'question':'If all roses are flowers, which statement is definitely true?','options':{'A':'All flowers are roses','B':'Roses are flowers','C':'No roses fade','D':'Some roses fade'},'answer':'B','explanation':'This is the stated relation.'},
{'question':'Choose the word closest in meaning to brief.','options':{'A':'Short','B':'Heavy','C':'Bright','D':'Distant'},'answer':'A','explanation':'Brief means short.'},
{'question':'A shop gives 10% discount on ₹500. What is the selling price?','options':{'A':'₹450','B':'₹460','C':'₹490','D':'₹550'},'answer':'A','explanation':'500 - 50 = 450.'},
{'question':'If CAT is coded as DBU, how is DOG coded?','options':{'A':'EPH','B':'EOG','C':'DPH','D':'FPI'},'answer':'A','explanation':'Each letter moves one position forward.'},
{'question':'A can complete a task in 10 days. What fraction is completed in one day?','options':{'A':'1/5','B':'1/10','C':'1/20','D':'10'},'answer':'B','explanation':'One day work = 1/10.'},
{'question':'What is the average of 10, 20 and 30?','options':{'A':'15','B':'20','C':'25','D':'30'},'answer':'B','explanation':'60/3 = 20.'},
{'question':'If today is Monday, what day will it be after 45 days?','options':{'A':'Tuesday','B':'Wednesday','C':'Thursday','D':'Friday'},'answer':'C','explanation':'45 mod 7 = 3; Monday + 3 = Thursday.'},
]
INTERVIEW_BANK={
'General CSE':[{'question':'Tell me about yourself and your technical interests.','focus':'Communication'},{'question':'Explain OOP principles with an example.','focus':'OOP'},{'question':'What is the difference between a process and a thread?','focus':'Operating Systems'},{'question':'What is normalization in DBMS?','focus':'DBMS'},{'question':'Explain TCP vs UDP.','focus':'Networks'},{'question':'What is time complexity? Give an example.','focus':'DSA'},{'question':'Describe a project you built and a challenge you solved.','focus':'Project'},{'question':'How would you debug a program with wrong output?','focus':'Problem solving'}],
'Data Analyst':[{'question':'What is the difference between mean and median?','focus':'Statistics'},{'question':'Explain INNER JOIN vs LEFT JOIN.','focus':'SQL'},{'question':'How would you handle missing values?','focus':'Data cleaning'},{'question':'What makes a dashboard useful?','focus':'Visualization'},{'question':'What is correlation and why does it not prove causation?','focus':'Statistics'},{'question':'Explain one analytics project you have done.','focus':'Project'},{'question':'How would you find an outlier?','focus':'Analysis'},{'question':'Describe your workflow from raw data to report.','focus':'Workflow'}],
'AI / ML':[{'question':'What is supervised learning?','focus':'ML basics'},{'question':'Classification vs regression?','focus':'ML basics'},{'question':'What is overfitting and how can it be reduced?','focus':'Model quality'},{'question':'Why split data into train and test sets?','focus':'Evaluation'},{'question':'Explain precision and recall.','focus':'Metrics'},{'question':'What is feature scaling?','focus':'Preprocessing'},{'question':'Describe an ML project you built.','focus':'Project'},{'question':'What is a confusion matrix?','focus':'Evaluation'}],
'Cybersecurity':[{'question':'What is phishing?','focus':'Security basics'},{'question':'Authentication vs authorization?','focus':'Security basics'},{'question':'What is least privilege?','focus':'Access control'},{'question':'What is SQL injection at a high level?','focus':'Web security'},{'question':'Why is multi-factor authentication useful?','focus':'Identity'},{'question':'How would you respond to a suspected security incident?','focus':'Incident response'},{'question':'What is hashing used for?','focus':'Cryptography'},{'question':'Describe a cybersecurity project you built.','focus':'Project'}]
}
