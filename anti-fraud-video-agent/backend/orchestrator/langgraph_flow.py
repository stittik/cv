"""
LangGraph Orchestration Flow
Coordinates 5 parallel security agents + decision engine
"""

from typing import TypedDict, Annotated, Sequence, Literal
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolExecutor
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
import asyncio
from datetime import datetime
from loguru import logger
import operator

from api_gateway.config import settings
from agents.liveness.detector import LivenessAgent
from agents.face_match.matcher import FaceMatchAgent
from agents.voice_biometrics.verifier import VoiceBiometricsAgent
from agents.secret_qa.verifier import SecretQAAgent
from agents.intent_verification.analyzer import IntentVerificationAgent
from services.monitoring.metrics import (
    verification_duration,
    agent_check_duration,
    verification_success_rate
)


class AgentState(TypedDict):
    """State shared across all agents"""
    # Session info
    session_id: str
    transaction_id: str
    customer_id: str
    amount: float
    beneficiary_name: str
    timestamp: str
    
    # Video call info
    video_call_url: str
    video_call_token: str
    video_stream_active: bool
    audio_stream_active: bool
    
    # Agent results
    liveness_result: dict
    face_match_result: dict
    voice_result: dict
    secret_qa_result: dict
    intent_result: dict
    
    # Decision
    final_decision: str  # "approved", "rejected", "escalated"
    decision_confidence: float
    decision_reason: str
    
    # Metadata
    messages: Annotated[Sequence[BaseMessage], operator.add]
    errors: list
    start_time: float
    end_time: float


class AntiFraudOrchestrator:
    """Main orchestrator for anti-fraud verification flow"""
    
    def __init__(self):
        self.liveness_agent = LivenessAgent()
        self.face_match_agent = FaceMatchAgent()
        self.voice_agent = VoiceBiometricsAgent()
        self.secret_qa_agent = SecretQAAgent()
        self.intent_agent = IntentVerificationAgent()
        
        # Initialize LLM based on configuration
        self.llm = self._init_llm()
        
        # Build the graph
        self.graph = self._build_graph()
    
    def _init_llm(self):
        """Initialize LLM based on provider configuration"""
        provider = settings.DEFAULT_LLM_PROVIDER.lower()
        
        if provider == "anthropic" and settings.ANTHROPIC_API_KEY:
            return ChatAnthropic(
                model=settings.DEFAULT_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS,
                anthropic_api_key=settings.ANTHROPIC_API_KEY
            )
        elif provider == "openai" and settings.OPENAI_API_KEY:
            return ChatOpenAI(
                model=settings.DEFAULT_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS,
                openai_api_key=settings.OPENAI_API_KEY
            )
        elif provider == "google" and settings.GOOGLE_API_KEY:
            return ChatGoogleGenerativeAI(
                model=settings.DEFAULT_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                max_output_tokens=settings.LLM_MAX_TOKENS,
                google_api_key=settings.GOOGLE_API_KEY
            )
        else:
            logger.warning(f"LLM provider {provider} not configured, using mock")
            return None
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine"""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("initialize", self.initialize_session)
        workflow.add_node("parallel_agents", self.run_parallel_agents)
        workflow.add_node("decision_engine", self.make_decision)
        workflow.add_node("escalate_to_human", self.escalate_to_human)
        workflow.add_node("finalize", self.finalize_session)
        
        # Define edges
        workflow.set_entry_point("initialize")
        workflow.add_edge("initialize", "parallel_agents")
        workflow.add_conditional_edges(
            "parallel_agents",
            self.should_escalate,
            {
                "decision": "decision_engine",
                "escalate": "escalate_to_human"
            }
        )
        workflow.add_edge("decision_engine", "finalize")
        workflow.add_edge("escalate_to_human", "finalize")
        workflow.add_edge("finalize", END)
        
        return workflow.compile()
    
    async def initialize_session(self, state: AgentState) -> AgentState:
        """Initialize verification session"""
        logger.info(f"Initializing session {state['session_id']} for transaction {state['transaction_id']}")
        
        state["start_time"] = datetime.now().timestamp()
        state["errors"] = []
        state["messages"] = [
            HumanMessage(content=f"Starting verification for transaction {state['transaction_id']}")
        ]
        
        # Initialize agent results
        state["liveness_result"] = {"status": "pending"}
        state["face_match_result"] = {"status": "pending"}
        state["voice_result"] = {"status": "pending"}
        state["secret_qa_result"] = {"status": "pending"}
        state["intent_result"] = {"status": "pending"}
        
        return state
    
    async def run_parallel_agents(self, state: AgentState) -> AgentState:
        """Run all 5 agents in parallel"""
        logger.info(f"Running parallel agents for session {state['session_id']}")
        
        start_time = datetime.now().timestamp()
        
        if settings.AGENT_PARALLEL_EXECUTION:
            # Run all agents concurrently
            results = await asyncio.gather(
                self._run_liveness_agent(state),
                self._run_face_match_agent(state),
                self._run_voice_agent(state),
                self._run_secret_qa_agent(state),
                self._run_intent_agent(state),
                return_exceptions=True
            )
            
            # Unpack results
            (
                state["liveness_result"],
                state["face_match_result"],
                state["voice_result"],
                state["secret_qa_result"],
                state["intent_result"]
            ) = results
            
            # Handle exceptions
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    agent_names = ["liveness", "face_match", "voice", "secret_qa", "intent"]
                    logger.error(f"Agent {agent_names[i]} failed: {result}")
                    state["errors"].append(f"{agent_names[i]}: {str(result)}")
        else:
            # Run sequentially (for debugging)
            state["liveness_result"] = await self._run_liveness_agent(state)
            state["face_match_result"] = await self._run_face_match_agent(state)
            state["voice_result"] = await self._run_voice_agent(state)
            state["secret_qa_result"] = await self._run_secret_qa_agent(state)
            state["intent_result"] = await self._run_intent_agent(state)
        
        duration = datetime.now().timestamp() - start_time
        verification_duration.observe(duration)
        
        logger.info(f"Parallel agents completed in {duration:.2f}s for session {state['session_id']}")
        
        return state
    
    async def _run_liveness_agent(self, state: AgentState) -> dict:
        """Run liveness detection agent"""
        start_time = datetime.now().timestamp()
        try:
            result = await self.liveness_agent.verify(
                session_id=state["session_id"],
                video_stream_url=state["video_call_url"]
            )
            duration = datetime.now().timestamp() - start_time
            agent_check_duration.labels(agent="liveness").observe(duration)
            
            verification_success_rate.labels(
                check_type="liveness",
                result="pass" if result["status"] == "passed" else "fail"
            ).inc()
            
            return result
        except Exception as e:
            logger.error(f"Liveness agent error: {e}")
            return {"status": "error", "error": str(e), "confidence": 0.0}
    
    async def _run_face_match_agent(self, state: AgentState) -> dict:
        """Run face matching agent"""
        start_time = datetime.now().timestamp()
        try:
            result = await self.face_match_agent.verify(
                session_id=state["session_id"],
                customer_id=state["customer_id"],
                video_stream_url=state["video_call_url"]
            )
            duration = datetime.now().timestamp() - start_time
            agent_check_duration.labels(agent="face_match").observe(duration)
            
            verification_success_rate.labels(
                check_type="face_match",
                result="pass" if result["status"] == "passed" else "fail"
            ).inc()
            
            return result
        except Exception as e:
            logger.error(f"Face match agent error: {e}")
            return {"status": "error", "error": str(e), "confidence": 0.0}
    
    async def _run_voice_agent(self, state: AgentState) -> dict:
        """Run voice biometrics agent"""
        start_time = datetime.now().timestamp()
        try:
            result = await self.voice_agent.verify(
                session_id=state["session_id"],
                customer_id=state["customer_id"],
                audio_stream_url=state["video_call_url"]
            )
            duration = datetime.now().timestamp() - start_time
            agent_check_duration.labels(agent="voice").observe(duration)
            
            verification_success_rate.labels(
                check_type="voice",
                result="pass" if result["status"] == "passed" else "fail"
            ).inc()
            
            return result
        except Exception as e:
            logger.error(f"Voice agent error: {e}")
            return {"status": "error", "error": str(e), "confidence": 0.0}
    
    async def _run_secret_qa_agent(self, state: AgentState) -> dict:
        """Run secret Q&A agent"""
        start_time = datetime.now().timestamp()
        try:
            result = await self.secret_qa_agent.verify(
                session_id=state["session_id"],
                customer_id=state["customer_id"],
                audio_stream_url=state["video_call_url"]
            )
            duration = datetime.now().timestamp() - start_time
            agent_check_duration.labels(agent="secret_qa").observe(duration)
            
            verification_success_rate.labels(
                check_type="secret_qa",
                result="pass" if result["status"] == "passed" else "fail"
            ).inc()
            
            return result
        except Exception as e:
            logger.error(f"Secret Q&A agent error: {e}")
            return {"status": "error", "error": str(e), "confidence": 0.0}
    
    async def _run_intent_agent(self, state: AgentState) -> dict:
        """Run intent verification agent"""
        start_time = datetime.now().timestamp()
        try:
            result = await self.intent_agent.verify(
                session_id=state["session_id"],
                transaction_id=state["transaction_id"],
                amount=state["amount"],
                beneficiary_name=state["beneficiary_name"],
                audio_stream_url=state["video_call_url"],
                llm=self.llm
            )
            duration = datetime.now().timestamp() - start_time
            agent_check_duration.labels(agent="intent").observe(duration)
            
            verification_success_rate.labels(
                check_type="intent",
                result="pass" if result["status"] == "passed" else "fail"
            ).inc()
            
            return result
        except Exception as e:
            logger.error(f"Intent agent error: {e}")
            return {"status": "error", "error": str(e), "confidence": 0.0}
    
    def should_escalate(self, state: AgentState) -> Literal["decision", "escalate"]:
        """Determine if we should escalate to human"""
        # Check if any agent has low confidence
        results = [
            state["liveness_result"],
            state["face_match_result"],
            state["voice_result"],
            state["secret_qa_result"],
            state["intent_result"]
        ]
        
        # If any agent has error or very low confidence, escalate
        for result in results:
            if result.get("status") == "error":
                return "escalate"
            confidence = result.get("confidence", 0.0)
            if 0.0 < confidence < settings.HITL_CONFIDENCE_THRESHOLD:
                return "escalate"
        
        return "decision"
    
    async def make_decision(self, state: AgentState) -> AgentState:
        """Make final decision based on all agent results"""
        logger.info(f"Making decision for session {state['session_id']}")
        
        results = {
            "liveness": state["liveness_result"],
            "face_match": state["face_match_result"],
            "voice": state["voice_result"],
            "secret_qa": state["secret_qa_result"],
            "intent": state["intent_result"]
        }
        
        # All checks must pass
        all_passed = all(
            result.get("status") == "passed" 
            for result in results.values()
        )
        
        # Calculate average confidence
        confidences = [
            result.get("confidence", 0.0) 
            for result in results.values()
            if result.get("confidence") is not None
        ]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        
        # Make decision
        if all_passed and avg_confidence >= settings.HITL_CONFIDENCE_THRESHOLD:
            state["final_decision"] = "approved"
            state["decision_confidence"] = avg_confidence
            state["decision_reason"] = "All security checks passed with high confidence"
        elif not all_passed:
            failed_checks = [
                name for name, result in results.items()
                if result.get("status") != "passed"
            ]
            state["final_decision"] = "rejected"
            state["decision_confidence"] = avg_confidence
            state["decision_reason"] = f"Failed checks: {', '.join(failed_checks)}"
        else:
            state["final_decision"] = "escalated"
            state["decision_confidence"] = avg_confidence
            state["decision_reason"] = "Low confidence, escalating to human agent"
        
        logger.info(
            f"Decision for session {state['session_id']}: "
            f"{state['final_decision']} (confidence: {state['decision_confidence']:.2f})"
        )
        
        return state
    
    async def escalate_to_human(self, state: AgentState) -> AgentState:
        """Escalate to human agent"""
        logger.warning(f"Escalating session {state['session_id']} to human agent")
        
        state["final_decision"] = "escalated"
        state["decision_reason"] = "Escalated to human agent for manual review"
        
        # In production, this would trigger a notification to human agents
        # and transfer the video call
        
        return state
    
    async def finalize_session(self, state: AgentState) -> AgentState:
        """Finalize the verification session"""
        state["end_time"] = datetime.now().timestamp()
        duration = state["end_time"] - state["start_time"]
        
        logger.info(
            f"Session {state['session_id']} finalized: "
            f"{state['final_decision']} in {duration:.2f}s"
        )
        
        state["messages"].append(
            AIMessage(content=f"Verification completed: {state['final_decision']}")
        )
        
        return state
    
    async def run(self, initial_state: dict) -> dict:
        """Run the complete verification flow"""
        logger.info(f"Starting verification flow for transaction {initial_state['transaction_id']}")
        
        try:
            # Run the graph
            final_state = await self.graph.ainvoke(initial_state)
            return final_state
        except Exception as e:
            logger.error(f"Orchestration error: {e}", exc_info=True)
            raise


# Global orchestrator instance
orchestrator = AntiFraudOrchestrator()
