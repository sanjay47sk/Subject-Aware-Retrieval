"""
Dataset Generator for EDU-02: Subject-Aware Educational Information Retrieval.
Generates structured multi-page academic PDFs with units, topics, and rich educational text
across Java, DBMS, Operating Systems, and Machine Learning.
"""

import os
from pathlib import Path

# Educational content dictionary structured by Subject -> Document Filename -> List of Pages
DATASET_CONTENT = {
    "Java": {
        "java_unit1.pdf": [
            {
                "unit": "Unit 1",
                "topic": "Introduction to Java and Object-Oriented Programming (OOP)",
                "content": """Unit 1: Introduction to Java and Object-Oriented Programming (OOP)
Topic: Java Architecture, JVM, and Basic Principles

Java is a class-based, object-oriented programming language designed for platform independence via the 'Write Once, Run Anywhere' (WORA) philosophy. When Java source code (.java) is compiled by javac, it is converted into bytecode (.class), which is executed by the Java Virtual Machine (JVM).

Core OOP Principles in Java:
1. Encapsulation: The bundling of data (attributes) and methods (behaviors) into a single unit (class), restricting direct access to components through access modifiers (private, protected, public, default) and providing getter/setter methods.
2. Abstraction: Hiding implementation details and showing only essential features to the user using abstract classes and interfaces.
3. Classes and Objects: A class is a blueprint or template from which individual objects are instantiated. Objects maintain state and behavior in heap memory.
4. Constructors: Special methods invoked during object creation. Java provides default constructors, parameterized constructors, and supports constructor overloading.
5. Garbage Collection: Automatic memory management in Java where the Garbage Collector identifies and deletes unreferenced objects in heap memory using algorithms like mark-and-sweep."""
            },
            {
                "unit": "Unit 1",
                "topic": "JVM Internals, Memory Management, and Access Control",
                "content": """Unit 1: Introduction to Java and Object-Oriented Programming (OOP)
Topic: JVM Architecture and Memory Areas

The Java Virtual Machine runtime data areas consist of:
- ClassLoader Subsystem: Responsible for loading, linking, and initializing .class files.
- Method Area: Stores class structures, constant pool, static variables, and method code.
- Heap Memory: Runtime data area where all class instances (objects) and arrays are allocated. Divided into Young Generation (Eden, S0, S1) and Old Generation (Tenured).
- Java Stack: Stores local variables, partial results, and stack frames for method invocations.
- Program Counter (PC) Register: Contains the address of the currently executing JVM instruction.
- Native Method Stack: Manages native method execution written in C/C++.

Access Modifiers in Java:
- 'private': Accessible only within the declaring class.
- 'default' (package-private): Accessible only within classes in the same package.
- 'protected': Accessible within the package and by subclasses in other packages.
- 'public': Accessible from any class anywhere in the application classpath."""
            }
        ],
        "java_unit2.pdf": [
            {
                "unit": "Unit 2",
                "topic": "Inheritance and Class Hierarchies",
                "content": """Unit 2: Inheritance and Interfaces
Topic: Class Hierarchy and Code Reusability

Inheritance is a fundamental OOP mechanism where a new class (subclass or derived class) inherits state and behaviors from an existing class (superclass or base class) using the 'extends' keyword.

Types of Inheritance in Java:
- Single Inheritance: A subclass inherits from one direct superclass (e.g., class Dog extends Animal).
- Multilevel Inheritance: A class extends another subclass in a chain (e.g., class Puppy extends Dog extends Animal).
- Hierarchical Inheritance: Multiple subclasses extend a single superclass (e.g., Dog extends Animal, Cat extends Animal).
- Note: Multiple inheritance of classes is NOT supported in Java to avoid the Diamond Problem ambiguity, but multiple inheritance of type is supported via interfaces.

The 'super' Keyword:
- super(): Used to invoke the immediate parent class constructor. Must be the first statement in the subclass constructor.
- super.method(): Used to call overridden parent class methods.
- super.variable: Used to access parent class fields shadowed by subclass fields."""
            },
            {
                "unit": "Unit 2",
                "topic": "Interfaces and Abstract Classes",
                "content": """Unit 2: Inheritance and Interfaces
Topic: Abstract Classes vs Interfaces in Java

Abstract Classes:
- Declared with the 'abstract' keyword and cannot be directly instantiated.
- Can have both abstract methods (without bodies) and concrete methods (with implementations).
- Can contain instance variables, constructors, and static methods.
- A class can extend only one abstract class.

Interfaces in Java:
- Declared with the 'interface' keyword. Represent a contract of behavior.
- In Java 8 and later, interfaces can contain abstract methods, 'default' methods (with implementation), and 'static' methods.
- All fields in an interface are implicitly 'public static final' (constants).
- A class can implement multiple interfaces using the 'implements' keyword (e.g., class ArrayList implements List, RandomAccess, Cloneable, Serializable).
- Key Differences: Interfaces achieve 100% abstraction and support multiple inheritance, while abstract classes provide partial abstraction with state maintenance."""
            }
        ],
        "java_unit3.pdf": [
            {
                "unit": "Unit 3",
                "topic": "Polymorphism and Dynamic Method Dispatch",
                "content": """Unit 3: Polymorphism, Exception Handling, and Collections
Topic: Polymorphism in Java

Polymorphism is the ability of an object or reference to take on multiple different forms. In Java, polymorphism is divided into two primary categories:

1. Compile-Time Polymorphism (Static Polymorphism / Method Overloading):
- Occurs when multiple methods in the same class share the exact same method name but have different parameter lists (different number of arguments, different data types, or different argument order).
- Resolved at compile-time by compiler method signature matching.
- Example: Math.max(int a, int b) vs Math.max(double a, double b).

2. Runtime Polymorphism (Dynamic Polymorphism / Method Overriding / Dynamic Method Dispatch):
- Occurs when a subclass provides a specific implementation of a method already defined in its superclass with the exact same name, return type (or covariant return type), and parameter list.
- An overridden method is invoked through a superclass reference variable (e.g., Animal a = new Dog(); a.makeSound();).
- The JVM resolves the call at runtime based on the actual object instance being referred to, using a virtual method table (vtable).
- The '@Override' annotation ensures compiler checks for correct overriding."""
            },
            {
                "unit": "Unit 3",
                "topic": "Exception Handling and Collections Framework",
                "content": """Unit 3: Polymorphism, Exception Handling, and Collections
Topic: Java Exception Hierarchy and Collections

Exception Handling Architecture:
- Root class: java.lang.Throwable, split into Exception and Error.
- Checked Exceptions: Subclasses of Exception (excluding RuntimeException) checked at compile time (e.g., IOException, SQLException). Must be handled using try-catch or declared with 'throws'.
- Unchecked Exceptions: Subclasses of RuntimeException (e.g., NullPointerException, ArrayIndexOutOfBoundsException, ArithmeticException).
- Structure: try { ... } catch (SpecificException e) { ... } finally { ... } where 'finally' executes regardless of exception occurrence (useful for resource cleanups).

Java Collections Framework:
- Collection Interface: Hierarchy includes List, Set, and Queue.
- List Interface: Ordered collection allowing duplicates. Implementations include ArrayList (dynamic array, fast random access O(1)) and LinkedList (doubly linked list, fast insertion/deletion O(1)).
- Set Interface: Unordered collection prohibiting duplicates. Implementations include HashSet (hash table O(1)) and TreeSet (Red-Black tree, sorted O(log n)).
- Map Interface: Key-value mapping. Implementations include HashMap (hash table, permits null) and ConcurrentHashMap (thread-safe partitioned locking)."""
            }
        ]
    },
    "DBMS": {
        "dbms_unit1.pdf": [
            {
                "unit": "Unit 1",
                "topic": "Database System Concepts and Architecture",
                "content": """Unit 1: Database System Concepts and Architecture
Topic: Three-Schema Architecture and Data Independence

A Database Management System (DBMS) is software designed to store, retrieve, manage, and manipulate structured data efficiently while guaranteeing data integrity, security, and multi-user concurrency.

ANSI/SPARC Three-Schema Architecture:
1. Physical Level (Internal Schema): Describes the physical storage structures, data access paths, indexing methods, and file organizations on persistent storage disks.
2. Conceptual Level (Conceptual Schema): Defines the global logical structure of the entire database, entities, attributes, relationships, constraints, and security rules without regard to physical storage.
3. External Level (View Schema): Tailored user views exposing only relevant subsets of data while hiding sensitive or unnecessary tables.

Data Independence:
- Logical Data Independence: Capacity to modify the conceptual schema without having to alter external schemas or application programs.
- Physical Data Independence: Capacity to alter the physical storage structure or indexing algorithms without modifying the conceptual or external schemas."""
            },
            {
                "unit": "Unit 1",
                "topic": "Entity-Relationship (ER) Model and Relational Keys",
                "content": """Unit 1: Database System Concepts and Architecture
Topic: ER Modeling and Relational Key Constraints

Entity-Relationship (ER) Modeling:
- Entity: Real-world object distinguishable from other objects (e.g., Student, Course). Strong entities have primary keys; weak entities depend on identifying owners.
- Attributes: Properties of entities (Simple, Composite, Multi-valued, Derived, Key attributes).
- Relationships: Associations between entities with cardinality ratios (1:1, 1:N, N:M) and participation constraints (Total, Partial).

Relational Keys:
- Super Key: A set of one or more attributes that uniquely identify a tuple within a relation.
- Candidate Key: A minimal super key (no proper subset is a super key).
- Primary Key: The candidate key explicitly chosen by the database designer to identify tuples uniquely. Cannot contain NULL values (Entity Integrity Constraint).
- Foreign Key: An attribute or collection of attributes in a table that references the primary key of another table, enforcing Referential Integrity."""
            }
        ],
        "dbms_unit2.pdf": [
            {
                "unit": "Unit 2",
                "topic": "Relational Algebra and SQL Queries",
                "content": """Unit 2: Relational Algebra, SQL, and Normalization
Topic: Relational Algebra Operations and Structured Query Language

Relational Algebra is a formal procedural query language consisting of operations that take relations as inputs and produce relations as outputs.

Fundamental Relational Algebra Operations:
- Selection (σ): Filters tuples satisfying a predicate (e.g., σ_salary > 50000(Employee)).
- Projection (π): Selects specified columns/attributes from a relation (e.g., π_name, dept(Employee)).
- Cartesian Product (×): Combines all tuples from relation R with all tuples from relation S.
- Union (∪) and Set Difference (-): Valid only between union-compatible relations.
- Join Operations (⨝): Natural Join, Theta Join, Inner Join, and Outer Joins (Left, Right, Full).

Structured Query Language (SQL):
- DDL (Data Definition): CREATE, ALTER, DROP, TRUNCATE.
- DML (Data Manipulation): SELECT, INSERT, UPDATE, DELETE.
- DCL & TCL (Control): GRANT, REVOKE, COMMIT, ROLLBACK, SAVEPOINT.
- Aggregations and Grouping: GROUP BY with HAVING clause for group filtering."""
            },
            {
                "unit": "Unit 2",
                "topic": "Functional Dependencies and Normalization",
                "content": """Unit 2: Relational Algebra, SQL, and Normalization
Topic: Database Normalization (1NF, 2NF, 3NF, BCNF)

Database Normalization is the systematic process of organizing relational schemas to eliminate data redundancy, prevent update anomalies (Insertion, Deletion, Modification anomalies), and maintain data integrity through functional dependencies (FD: X → Y).

Normal Forms:
1. First Normal Form (1NF): A relation is in 1NF if and only if all attribute values are atomic (indivisible) and no repeating groups or multi-valued attributes exist.
2. Second Normal Form (2NF): A relation is in 2NF if it is in 1NF and every non-prime attribute is fully functionally dependent on the entire primary key (no partial dependencies).
3. Third Normal Form (3NF): A relation is in 3NF if it is in 2NF and no non-prime attribute is transitively dependent on the primary key (no transitive dependencies X → Y and Y → Z). For every FD X → A, either X is a super key or A is a prime attribute.
4. Boyce-Codd Normal Form (BCNF): A stricter version of 3NF. For every non-trivial functional dependency X → A, X must be a super key.
- Desirable properties of decomposition: Lossless Join Decomposition and Dependency Preservation."""
            }
        ],
        "dbms_unit3.pdf": [
            {
                "unit": "Unit 3",
                "topic": "Transaction Processing and ACID Properties",
                "content": """Unit 3: Transaction Management, Concurrency Control, and Indexing
Topic: Transaction Concepts and ACID Guarantees

A Transaction is a logical unit of database processing containing a sequence of read and write operations that must execute either completely or not at all.

ACID Properties of Transactions:
1. Atomicity: The 'all-or-nothing' property. Either all operations of the transaction succeed and commit, or in the event of failure, all changes are rolled back to the initial state (managed by Transaction Recovery Subsystem & Write-Ahead Logging WAL).
2. Consistency: A transaction must transform the database from one valid consistent state satisfying all integrity constraints to another consistent state.
3. Isolation: The execution of concurrent transactions must be transparent to one another. Intermediate states of a transaction are hidden from other concurrent transactions (managed by Concurrency Control Manager).
4. Durability: Once a transaction commits, its updates are permanently recorded in non-volatile storage and survive any subsequent system crashes."""
            },
            {
                "unit": "Unit 3",
                "topic": "Concurrency Control, Serializability, and Indexing",
                "content": """Unit 3: Transaction Management, Concurrency Control, and Indexing
Topic: Concurrency Control Protocols and Database Indexing

Concurrency Anomalies:
- Dirty Read (Read Uncommitted data), Non-Repeatable Read, Phantom Read, and Lost Updates.

Concurrency Control Protocols:
- Conflict Serializability: A schedule is conflict serializable if its conflict graph (precedence graph) has no cycles.
- Two-Phase Locking (2PL): Growing Phase (locks acquired, none released) and Shrinking Phase (locks released, none acquired). Strict 2PL prevents cascading rollbacks by holding exclusive locks until transaction commit.
- Deadlock Handling: Wait-For Graphs (WFG) for cycle detection, and timestamp-based schemes (Wait-Die, Wound-Wait) for deadlock prevention.

Database Indexing:
- B-Trees and B+ Trees: Balanced search tree data structures used in DBMS for fast indexed lookups, range queries, and disk I/O optimization. In B+ Trees, all data records are located in the leaf nodes, linked sequentially."""
            }
        ]
    },
    "Operating_Systems": {
        "os_unit1.pdf": [
            {
                "unit": "Unit 1",
                "topic": "Operating System Functions and Process Management",
                "content": """Unit 1: OS Fundamentals, Processes, and CPU Scheduling
Topic: OS Kernel, Process States, and Process Control Block (PCB)

An Operating System (OS) is system software that acts as an intermediary between computer hardware and user application programs. It manages hardware resources (CPU, memory, storage, I/O devices) and provides a secure abstraction layer via system calls.

Process Management Concepts:
- Process: A program in execution. Contains program counter, stack, data segment, and heap.
- Process Control Block (PCB): The kernel data structure storing all information about a process: Process ID (PID), Program Counter, CPU registers, Process State, CPU scheduling information, Memory management info, and I/O status info.
- Process Lifecycle States:
  1. New: Process is being created.
  2. Ready: Process is loaded in main memory waiting for CPU assignment.
  3. Running: CPU is executing process instructions.
  4. Waiting / Blocked: Process is waiting for an I/O event or signal.
  5. Terminated: Process has finished execution and kernel reclaims resources.
- Context Switching: The mechanism of saving the state of the currently running process into its PCB and restoring the state of another ready process to resume execution."""
            },
            {
                "unit": "Unit 1",
                "topic": "CPU Scheduling Algorithms and Multithreading",
                "content": """Unit 1: OS Fundamentals, Processes, and CPU Scheduling
Topic: CPU Scheduling Algorithms and Performance Metrics

CPU Scheduling is the process by which the OS kernel's short-term scheduler (CPU scheduler) selects a process from the ready queue and allocates the CPU core to it.

Scheduling Metrics:
- CPU Utilization: Percentage of time the CPU is busy.
- Throughput: Number of processes completed per unit time.
- Turnaround Time: Total time elapsed from process arrival to process termination.
- Waiting Time: Total time spent by a process in the ready queue.
- Response Time: Time from request submission to the first response generated.

CPU Scheduling Algorithms:
1. First-Come, First-Served (FCFS): Non-preemptive. Suffers from Convoy Effect where short processes wait behind a long process.
2. Shortest Job First (SJF) / Shortest Remaining Time First (SRTF): Optimal minimum average waiting time. Preemptive version is SRTF. Can cause starvation for long bursts.
3. Round Robin (RR): Preemptive scheduling where each ready process is allocated a fixed time quantum (slice). Balances responsiveness.
4. Priority Scheduling: CPU allocated to highest priority process. Aging technique prevents indefinite starvation.
5. Multilevel Feedback Queue (MLFQ): Multiple queues with dynamic priority adjustments."""
            }
        ],
        "os_unit2.pdf": [
            {
                "unit": "Unit 2",
                "topic": "Process Synchronization and Critical Section Problem",
                "content": """Unit 2: Process Synchronization and Deadlocks
Topic: Critical Section, Semaphores, and Mutexes

Concurrent processes sharing resources require synchronization to prevent race conditions (where the outcome depends on the non-deterministic order of execution).

The Critical Section Problem:
A code segment where shared variables or tables are accessed. Any valid synchronization solution must satisfy three essential requirements:
1. Mutual Exclusion: If process P is executing in its critical section, no other process can execute in its critical section.
2. Progress: If no process is in its critical section and some wish to enter, only processes not in their remainder section can participate in deciding who enters next.
3. Bounded Waiting: A bound must exist on the number of times other processes are allowed to enter their critical sections after a process has made a request.

Synchronization Primitives:
- Mutex Lock: A binary lock mechanism supporting acquire() and release() for mutual exclusion.
- Semaphore: An integer variable accessed via two atomic operations: wait() (decrement) and signal() (increment). Counting semaphores control access to a finite pool of resources.
- Classical Problems: Producer-Consumer (Bounded Buffer), Readers-Writers Problem, Dining Philosophers Problem."""
            },
            {
                "unit": "Unit 2",
                "topic": "Deadlock Detection, Prevention, and Avoidance",
                "content": """Unit 2: Process Synchronization and Deadlocks
Topic: Deadlock Characterization and Banker's Algorithm

A Deadlock is a state where a set of processes are permanently blocked because each process holds a resource and is waiting for another resource held by another process in the same set.

Coffman's Four Necessary Deadlock Conditions:
1. Mutual Exclusion: At least one resource must be held in a non-shareable mode.
2. Hold and Wait: A process holding at least one resource is waiting to acquire additional resources held by other processes.
3. No Preemption: Resources cannot be forcibly preempted from a holding process; they are released voluntarily.
4. Circular Wait: A closed chain of processes P0 -> P1 -> ... -> Pn -> P0 where each waits for a resource held by the next.

Deadlock Handling Strategies:
- Deadlock Prevention: Invalidate at least one of the 4 Coffman conditions (e.g., total resource ordering).
- Deadlock Avoidance: The OS uses knowledge of future resource requests to ensure system remains in a 'Safe State'. Banker's Algorithm evaluates safety before allocating requested resources.
- Deadlock Detection & Recovery: Resource Allocation Graphs (RAG), cycle detection, process termination, or resource preemption."""
            }
        ],
        "os_unit3.pdf": [
            {
                "unit": "Unit 3",
                "topic": "Memory Management and Paging",
                "content": """Unit 3: Memory Management, Virtual Memory, and File Systems
Topic: Memory Allocation, Paging, and Address Translation

Main Memory Management:
The OS manages the physical RAM and provides memory protection via base and limit registers.

Paging Architecture:
- Non-contiguous memory allocation technique eliminating external fragmentation.
- Logical memory is divided into fixed-size blocks called Pages.
- Physical memory (RAM) is divided into equal fixed-size blocks called Frames.
- Page Table: Maintained per process by the OS kernel, mapping logical page numbers (p) to physical frame numbers (f).
- Logical Address structure: (Page Number p, Offset d).
- Translation Lookaside Buffer (TLB): A fast hardware associative cache storing recent page-to-frame translations.
- Effective Memory Access Time (EMAT) = Hit_Ratio * (TLB_access + RAM_access) + (1 - Hit_Ratio) * (TLB_access + 2 * RAM_access)."""
            },
            {
                "unit": "Unit 3",
                "topic": "Virtual Memory, Demand Paging, and Page Replacement",
                "content": """Unit 3: Memory Management, Virtual Memory, and File Systems
Topic: Virtual Memory, Thrashing, and Page Replacement Algorithms

Virtual Memory:
Separates logical user memory from physical storage, allowing execution of processes that exceed available physical RAM.

Demand Paging & Page Faults:
- Pages are loaded into RAM only when referenced during execution.
- If a referenced page is not present in RAM (valid-invalid bit is 'invalid'), a Page Fault interrupt is generated.
- The OS trap handler locates the page on backing store disk, selects a victim frame, swaps in the required page, updates page table, and restarts the instruction.

Page Replacement Algorithms:
1. FIFO (First-In, First-Out): Replaces oldest page. Suffers from Belady's Anomaly (more frames can lead to more page faults).
2. Optimal Page Replacement (OPT): Replaces the page that will not be used for the longest future period. Serves as theoretical upper bound benchmark.
3. Least Recently Used (LRU): Replaces page unreferenced for the longest past duration (stack or counter implementation).
4. Thrashing: Occurs when a process spends more time swapping pages in and out than executing instructions due to insufficient frame allocation. Controlled by Working Set Model."""
            }
        ]
    },
    "Machine_Learning": {
        "ml_unit1.pdf": [
            {
                "unit": "Unit 1",
                "topic": "Foundations of Machine Learning and Supervised Learning",
                "content": """Unit 1: Foundations of Machine Learning and Supervised Learning
Topic: Machine Learning Taxonomies, Linear Regression, and Gradient Descent

Machine Learning (ML) is a subfield of Artificial Intelligence focused on building algorithms that learn patterns from empirical training data to make predictions or decisions on unseen observations without explicit rule programming.

Learning Paradigms:
1. Supervised Learning: Training data consists of input features (X) paired with ground-truth labels (y). Divided into Regression (continuous target) and Classification (discrete class label).
2. Unsupervised Learning: Learning hidden structures, distributions, or groupings from unlabeled data (clustering, dimensionality reduction).
3. Reinforcement Learning: An agent learns optimal policy actions through environmental rewards and penalties.

Supervised Algorithms:
- Linear Regression: Models linear relationship y = w^T * x + b by minimizing Mean Squared Error (MSE) loss.
- Gradient Descent: First-order optimization algorithm iteratively updating model parameters in the direction of the negative gradient: w = w - alpha * grad_w(Loss). Variants include Batch, Stochastic (SGD), and Mini-batch Gradient Descent.
- Logistic Regression: Classification algorithm applying the Sigmoid activation function sigma(z) = 1 / (1 + exp(-z)) to output probability distributions."""
            },
            {
                "unit": "Unit 1",
                "topic": "Decision Trees, Entropy, and Ensemble Methods",
                "content": """Unit 1: Foundations of Machine Learning and Supervised Learning
Topic: Decision Tree Induction and Ensemble Learning

Decision Trees:
Non-parametric supervised model that partitions feature space recursively into homogeneous decision regions based on purity metrics.
- Entropy: Measure of impurity in dataset S: H(S) = -sum(p_i * log2(p_i)).
- Information Gain: Reduction in entropy achieved by splitting on feature A: IG(S, A) = H(S) - sum(|S_v|/|S| * H(S_v)) (used in ID3 algorithm).
- Gini Impurity: Alternative split criterion used in CART: Gini(S) = 1 - sum(p_i^2).

Ensemble Learning Methods:
- Bagging (Bootstrap Aggregating): Reduces variance by training multiple base learners in parallel on bootstrap sample subsets and aggregating their votes. (e.g., Random Forests with random feature subspace selection).
- Boosting: Reduces bias by training weak base learners sequentially, where each learner focuses on correcting mistakes made by previous models. (e.g., AdaBoost, Gradient Boosting, XGBoost, LightGBM).
- Stacking: Combines heterogeneous base models using a meta-classifier."""
            }
        ],
        "ml_unit2.pdf": [
            {
                "unit": "Unit 2",
                "topic": "Model Evaluation, Overfitting, and Generalization",
                "content": """Unit 2: Model Evaluation, Overfitting, and Regularization
Topic: Generalization Error, Overfitting, and Bias-Variance Tradeoff

Why Does a Model Perform Poorly on Unseen Data?
When an ML model achieves high training accuracy but fails to generalize to unseen test data, it is typically suffering from Overfitting (high variance). The model has memorized noise, outliers, and spurious correlations in the training set rather than learning true underlying patterns.

Bias-Variance Decomposition:
- Bias (Underfitting): Error introduced by overly simplistic assumptions in the model. High bias models fail to capture complex data structures.
- Variance (Overfitting): Sensitivity of the model to small fluctuations in the training dataset. High variance models fit training data too closely.
- Total Generalization Error = Bias^2 + Variance + Irreducible Noise.

Mitigating Overfitting & Improving Generalization:
1. Cross-Validation: K-Fold Cross-Validation splits data into K subsets to evaluate model stability across multiple validation folds.
2. Regularization (L1 & L2): Penalizes large parameter weights in the loss function.
3. Early Stopping: Halts iterative training when validation loss stops improving.
4. Data Augmentation & Gathering More Data: Exposes model to wider sample distributions.
5. Feature Selection / Dimensionality Reduction: Eliminates noisy or irrelevant features."""
            },
            {
                "unit": "Unit 2",
                "topic": "Regularization Techniques and Classification Metrics",
                "content": """Unit 2: Model Evaluation, Overfitting, and Regularization
Topic: L1/L2 Regularization and Performance Evaluation Metrics

Regularization Techniques:
- L2 Regularization (Ridge Regression / Weight Decay): Adds penalty term lambda * sum(w_j^2) to loss function. Drives weights toward zero without forcing exact zeros, shrinking parameter magnitude.
- L1 Regularization (Lasso Regression): Adds penalty term lambda * sum(|w_j|) to loss. Produces sparse models by driving coefficients of uninformative features to exactly zero (performing automatic feature selection).
- ElasticNet: Combines L1 and L2 penalties.
- Dropout: Regularization technique in deep neural networks randomly deactivating a fraction p of neurons during training.

Classification Evaluation Metrics:
- Confusion Matrix: True Positives (TP), True Negatives (TN), False Positives (FP), False Negatives (FN).
- Accuracy = (TP + TN) / (TP + TN + FP + FN). Can be misleading for imbalanced datasets.
- Precision = TP / (TP + FP). Proportion of positive predictions that were correct.
- Recall (Sensitivity) = TP / (TP + FN). Proportion of actual positives correctly identified.
- F1-Score = 2 * (Precision * Recall) / (Precision + Recall). Harmonic mean of Precision and Recall.
- ROC-AUC: Area under the Receiver Operating Characteristic curve plotting True Positive Rate vs False Positive Rate across all classification thresholds."""
            }
        ],
        "ml_unit3.pdf": [
            {
                "unit": "Unit 3",
                "topic": "Unsupervised Learning and Clustering",
                "content": """Unit 3: Unsupervised Learning, Neural Networks, and Deep Learning
Topic: Clustering Algorithms and Dimensionality Reduction

Unsupervised Learning identifies latent patterns and cluster structures in unlabelled datasets.

Clustering Algorithms:
1. K-Means Clustering: Partitioning algorithm minimizing within-cluster sum of squares (inertia). Iteratively assigns points to nearest centroid and updates centroid coordinates. Evaluated via Silhouette Score and Elbow Method.
2. Hierarchical Clustering: Agglomerative (bottom-up merge) and Divisive (top-down split) generating dendrogram visualizations.
3. DBSCAN (Density-Based Spatial Clustering): Groups points in high-density regions separated by low-density noise. Handles arbitrary shapes and detects anomalies without pre-specifying K.

Dimensionality Reduction:
- Principal Component Analysis (PCA): Unsupervised linear technique projecting data onto orthogonal principal axes that maximize variance using Singular Value Decomposition (SVD) of covariance matrix.
- t-SNE & UMAP: Non-linear manifold learning algorithms preserving local neighbor structures for high-dimensional visualization."""
            },
            {
                "unit": "Unit 3",
                "topic": "Neural Networks, Backpropagation, and Deep Architectures",
                "content": """Unit 3: Unsupervised Learning, Neural Networks, and Deep Learning
Topic: Artificial Neural Networks, Activation Functions, and Architectures

Artificial Neural Networks (ANN):
Composed of interconnected layers of artificial neurons (perceptrons) computing y = sigma(W * x + b).

Activation Functions:
- Sigmoid: Maps values to (0, 1). Suffers from vanishing gradient problem in deep layers.
- Tanh: Zero-centered activation mapping to (-1, 1).
- Rectified Linear Unit (ReLU): f(x) = max(0, x). Computationally efficient and mitigates vanishing gradient. Leaky ReLU avoids dying ReLU problem.
- Softmax: Converts raw logits into normalized probability distribution across multiple classes.

Backpropagation Algorithm:
Computes the analytical gradient of the loss function with respect to all network weights using the mathematical Chain Rule of calculus. Gradients are propagated backwards from output layer to input layer to perform optimizer parameter updates (Adam, RMSProp).

Deep Learning Architectures:
- Convolutional Neural Networks (CNN): Uses convolution filters, pooling, and feature maps for computer vision.
- Transformers & Self-Attention: Modern architecture using Multi-Head Attention mechanisms for NLP and semantic retrieval embeddings."""
            }
        ]
    }
}


def generate_pdfs():
    """Generates all academic sample PDFs in data/{Subject}/ folders."""
    import fitz  # PyMuPDF

    base_dir = Path("data")
    base_dir.mkdir(exist_ok=True)

    print("=" * 60)
    print("Generating Academic Dataset PDFs for EDU-02 Prototype")
    print("=" * 60)

    total_docs = 0
    total_pages = 0

    for subject, docs in DATASET_CONTENT.items():
        subject_dir = base_dir / subject
        subject_dir.mkdir(parents=True, exist_ok=True)

        for filename, pages in docs.items():
            file_path = subject_dir / filename
            doc = fitz.open()

            for page_idx, page_data in enumerate(pages, start=1):
                # Standard Letter dimensions: 612 x 792 pt
                page = doc.new_page(width=612, height=792)

                # Page header banner
                rect_header = fitz.Rect(36, 36, 576, 75)
                page.draw_rect(rect_header, color=(0.15, 0.25, 0.45), fill=(0.92, 0.94, 0.98))
                
                header_title = f"{subject.replace('_', ' ')} Academic Courseware - {page_data['unit']}"
                page.insert_text((45, 55), header_title, fontsize=12, color=(0.1, 0.2, 0.4))
                page.insert_text((45, 68), f"Topic: {page_data['topic']}", fontsize=9, color=(0.3, 0.35, 0.45))

                # Main text content box
                text_rect = fitz.Rect(45, 90, 567, 720)
                page.insert_textbox(
                    text_rect,
                    page_data["content"],
                    fontsize=10,
                    fontname="helv",
                    color=(0.1, 0.1, 0.1),
                    align=fitz.TEXT_ALIGN_LEFT
                )

                # Footer
                footer_line = fitz.Rect(36, 740, 576, 741)
                page.draw_rect(footer_line, color=(0.7, 0.7, 0.7), fill=(0.7, 0.7, 0.7))
                page.insert_text((45, 755), f"Subject: {subject} | Source: {filename}", fontsize=8, color=(0.4, 0.4, 0.4))
                page.insert_text((520, 755), f"Page {page_idx}", fontsize=8, color=(0.4, 0.4, 0.4))

                total_pages += 1

            doc.save(str(file_path))
            doc.close()
            total_docs += 1
            print(f"  [+] Created {file_path} ({len(pages)} pages)")

    print("-" * 60)
    print(f"Dataset generated successfully! {total_docs} PDFs, {total_pages} total pages created.")
    print("=" * 60)


if __name__ == "__main__":
    generate_pdfs()
