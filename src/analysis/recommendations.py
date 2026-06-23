from typing import List

RECOMMENDATION_DATABASE = {
    "Python": "Learn advanced Python concepts, decorators, context managers, and concurrency.",
    "Java": "Learn core Java concepts, multithreading, and OOP design patterns.",
    "C++": "Learn memory management, pointers, STL containers, and modern C++ features.",
    "JavaScript": "Learn async programming, promises, event loop, and modern ECMAScript standards.",
    "Machine Learning": "Learn regression, classification algorithms, validation techniques, and feature engineering.",
    "Deep Learning": "Learn neural networks, activation functions, backpropagation, and optimization methods.",
    "NLP": "Learn tokenization, embeddings, transformers, and sequence-to-sequence modeling.",
    "Computer Vision": "Learn image processing, convolutional neural networks, object detection, and segmentation.",
    "TensorFlow": "Learn model compilation, custom layers, tf.data pipelines, and distributed training.",
    "PyTorch": "Learn tensors, autograd, custom neural network modules, and dataloaders.",
    "Scikit-learn": "Learn model selection, scaling data, estimators, and cross-validation.",
    "LangChain": "Learn prompts, chains, memory mechanisms, and agentic integrations.",
    "LangGraph": "Learn LangGraph state management, nodes, edges, and workflow orchestration.",
    "ChromaDB": "Learn vector databases, metadata filtering, similarity searches, and collections.",
    "FAISS": "Learn index construction, nearest neighbor search algorithms, and vector space scaling.",
    "OpenAI": "Learn LLM API interaction, fine-tuning, system prompting strategies, and token bounds.",
    "Gemini": "Learn Gemini multimodal capabilities, multimodal prompting, and structured schema generations.",
    "CrewAI": "Learn multi-agent collaboration structures, task delegations, and agent memories.",
    "RAG": "Learn document parsing, chunking strategies, embeddings indexing, and query expansions.",
    "AWS": "Learn EC2, S3, IAM, Lambda, and serverless architectures.",
    "Azure": "Learn Azure VMs, blob storage, Active Directory, and Azure Functions.",
    "GCP": "Learn Compute Engine, Cloud Storage, IAM, and BigQuery analytics.",
    "PostgreSQL": "Learn relational databases, indexing, joins, and SQL optimization.",
    "MySQL": "Learn query tuning, database normalization, indexing, and storage engines.",
    "MongoDB": "Learn NoSQL database architectures, document schemas, aggregation frameworks, and indexing."
}

def generate_learning_recommendations(missing_skills: List[str]) -> List[str]:
    """Maps a list of missing skills to structured learning recommendations."""
    recommendations = []
    for skill in missing_skills:
        rec = RECOMMENDATION_DATABASE.get(skill)
        if rec:
            recommendations.append(f"{skill}: {rec}")
        else:
            recommendations.append(f"{skill}: Learn the core fundamentals, best practices, and integration patterns.")
    return recommendations
