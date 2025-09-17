"""
SuperNova AI RAG Document Processor
Ingests and processes financial documents for the agentic RAG system
"""

import os
import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import json
from datetime import datetime
import requests
import feedparser
import yfinance as yf

# Document processing
import PyPDF2
from docx import Document
import pandas as pd
from bs4 import BeautifulSoup

# Text processing
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer

# Vector storage
import chromadb
from chromadb.utils import embedding_functions

# Import enhanced AI service
from enhanced_ai_service import enhanced_ai_service
from backend.data_ingestion.ingestors import SECIngestor, FREDIngestor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RAGDocumentProcessor:
    """Process and ingest financial documents into the RAG system"""

    def __init__(self):
        self.enhanced_ai = enhanced_ai_service
        self.sec = SECIngestor()
        self.fred = FREDIngestor()

        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""]
        )

        # Financial data sources
        self.financial_news_feeds = [
            "https://feeds.finance.yahoo.com/rss/2.0/headline",
            "https://www.sec.gov/rss/edgar_filings.xml",
            "https://feeds.marketwatch.com/marketwatch/topstories/"
        ]

        logger.info("RAG Document Processor initialized")

    async def process_pdf_document(self, file_path: str, metadata: Dict[str, Any] = None) -> bool:
        """Process PDF financial document"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""

                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"

            # Split into chunks
            chunks = self.text_splitter.split_text(text)

            # Add metadata
            doc_metadata = {
                "source": file_path,
                "document_type": "pdf",
                "processed_date": datetime.now().isoformat(),
                "chunk_count": len(chunks),
                **(metadata or {})
            }

            # Add each chunk to RAG system
            for i, chunk in enumerate(chunks):
                chunk_metadata = {
                    **doc_metadata,
                    "chunk_id": i,
                    "chunk_text_length": len(chunk)
                }

                await self.enhanced_ai.add_financial_document(chunk, chunk_metadata)

            logger.info(f"Processed PDF: {file_path} ({len(chunks)} chunks)")
            return True

        except Exception as e:
            logger.error(f"Error processing PDF {file_path}: {e}")
            return False

    async def process_word_document(self, file_path: str, metadata: Dict[str, Any] = None) -> bool:
        """Process Word financial document"""
        try:
            doc = Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])

            # Split into chunks
            chunks = self.text_splitter.split_text(text)

            # Add metadata
            doc_metadata = {
                "source": file_path,
                "document_type": "docx",
                "processed_date": datetime.now().isoformat(),
                "chunk_count": len(chunks),
                **(metadata or {})
            }

            # Add each chunk to RAG system
            for i, chunk in enumerate(chunks):
                chunk_metadata = {
                    **doc_metadata,
                    "chunk_id": i,
                    "chunk_text_length": len(chunk)
                }

                await self.enhanced_ai.add_financial_document(chunk, chunk_metadata)

            logger.info(f"Processed Word doc: {file_path} ({len(chunks)} chunks)")
            return True

        except Exception as e:
            logger.error(f"Error processing Word doc {file_path}: {e}")
            return False

    async def process_csv_financial_data(self, file_path: str, metadata: Dict[str, Any] = None) -> bool:
        """Process CSV financial data"""
        try:
            df = pd.read_csv(file_path)

            # Convert dataframe to text representation
            text = f"Financial Data from {file_path}\n"
            text += f"Shape: {df.shape[0]} rows, {df.shape[1]} columns\n"
            text += f"Columns: {', '.join(df.columns)}\n\n"

            # Add summary statistics
            if df.select_dtypes(include=['number']).shape[1] > 0:
                text += "Summary Statistics:\n"
                text += df.describe().to_string()
                text += "\n\n"

            # Add sample data
            text += "Sample Data (first 10 rows):\n"
            text += df.head(10).to_string()

            # Split into chunks
            chunks = self.text_splitter.split_text(text)

            # Add metadata
            doc_metadata = {
                "source": file_path,
                "document_type": "csv",
                "processed_date": datetime.now().isoformat(),
                "chunk_count": len(chunks),
                "data_shape": f"{df.shape[0]}x{df.shape[1]}",
                "columns": list(df.columns),
                **(metadata or {})
            }

            # Add each chunk to RAG system
            for i, chunk in enumerate(chunks):
                chunk_metadata = {
                    **doc_metadata,
                    "chunk_id": i,
                    "chunk_text_length": len(chunk)
                }

                await self.enhanced_ai.add_financial_document(chunk, chunk_metadata)

            logger.info(f"Processed CSV: {file_path} ({len(chunks)} chunks)")
            return True

        except Exception as e:
            logger.error(f"Error processing CSV {file_path}: {e}")
            return False

    async def ingest_sec_filing(self, company_symbol: str, filing_type: str = "10-K") -> bool:
        """Ingest SEC filing for a company using open sources when available"""
        try:
            # Try SEC libraries
            filings = await self.sec.fetch_latest_filings(company_symbol, forms=[filing_type], limit=1)
            if filings:
                doc = filings[0]
                filing_text = doc.get("text", "")
                company_name = doc.get("metadata", {}).get("company_name", company_symbol)
            else:
                # Fallback to yfinance summary
                ticker = yf.Ticker(company_symbol)
                info = ticker.info
                company_name = info.get('longName', company_symbol)
                filing_text = info.get('longBusinessSummary', 'Business summary not available')

            if not filing_text:
                logger.warning(f"No filing text found for {company_symbol} {filing_type}")
                return False

            chunks = self.text_splitter.split_text(filing_text)
            doc_metadata = {
                "source": f"SEC_{filing_type}_{company_symbol}",
                "document_type": "sec_filing",
                "filing_type": filing_type,
                "company_symbol": company_symbol,
                "company_name": company_name,
                "processed_date": datetime.now().isoformat(),
                "chunk_count": len(chunks)
            }

            for i, chunk in enumerate(chunks):
                chunk_metadata = {**doc_metadata, "chunk_id": i, "chunk_text_length": len(chunk)}
                await self.enhanced_ai.add_financial_document(chunk, chunk_metadata)

            logger.info(f"Ingested {filing_type} filing for {company_symbol} ({len(chunks)} chunks)")
            return True

        except Exception as e:
            logger.error(f"Error ingesting SEC filing for {company_symbol}: {e}")
            return False

    async def ingest_fred_series(self, series_ids: List[str], start: str = None, end: str = None) -> int:
        """Ingest FRED macro time series into RAG as insights"""
        try:
            data = await self.fred.fetch_series(series_ids, start, end)
            count = 0
            for sid, df in data.items():
                if df is None or df.empty:
                    continue
                # Create summary text
                text = f"FRED Series {sid} ({start or 'beginning'} to {end or 'latest'})\n"
                text += df.tail(12).to_string()  # last 12 points
                metadata = {
                    "source": "FRED",
                    "document_type": "macro_series",
                    "series_id": sid,
                    "processed_date": datetime.now().isoformat()
                }
                await self.enhanced_ai.add_market_insight(text, metadata)
                count += 1
            logger.info(f"Ingested {count} FRED series: {series_ids}")
            return count
        except Exception as e:
            logger.error(f"Error ingesting FRED series {series_ids}: {e}")
            return 0

    async def ingest_financial_news(self, limit: int = 50) -> int:
        """Ingest latest financial news articles"""
        articles_processed = 0

        for feed_url in self.financial_news_feeds:
            try:
                feed = feedparser.parse(feed_url)

                for entry in feed.entries[:limit]:
                    article_text = f"""
                    Financial News Article

                    Title: {entry.get('title', 'No title')}
                    Published: {entry.get('published', 'Unknown date')}
                    Source: {feed.feed.get('title', 'Unknown source')}

                    Summary:
                    {entry.get('summary', 'No summary available')}

                    Link: {entry.get('link', 'No link')}
                    """

                    # Add metadata
                    metadata = {
                        "source": "financial_news",
                        "document_type": "news_article",
                        "title": entry.get('title', 'No title'),
                        "published_date": entry.get('published', 'Unknown'),
                        "feed_source": feed.feed.get('title', 'Unknown'),
                        "link": entry.get('link', ''),
                        "processed_date": datetime.now().isoformat()
                    }

                    await self.enhanced_ai.add_market_insight(article_text, metadata)
                    articles_processed += 1

            except Exception as e:
                logger.error(f"Error processing news feed {feed_url}: {e}")

        logger.info(f"Ingested {articles_processed} financial news articles")
        return articles_processed

    async def ingest_market_research_report(self, report_text: str,
                                          company_symbol: str = None,
                                          analyst_firm: str = None,
                                          report_date: str = None) -> bool:
        """Ingest market research report"""
        try:
            # Split into chunks
            chunks = self.text_splitter.split_text(report_text)

            # Add metadata
            doc_metadata = {
                "source": "market_research",
                "document_type": "research_report",
                "company_symbol": company_symbol,
                "analyst_firm": analyst_firm,
                "report_date": report_date,
                "processed_date": datetime.now().isoformat(),
                "chunk_count": len(chunks)
            }

            # Add each chunk to RAG system
            for i, chunk in enumerate(chunks):
                chunk_metadata = {
                    **doc_metadata,
                    "chunk_id": i,
                    "chunk_text_length": len(chunk)
                }

                await self.enhanced_ai.add_financial_document(chunk, chunk_metadata)

            logger.info(f"Ingested market research report ({len(chunks)} chunks)")
            return True

        except Exception as e:
            logger.error(f"Error ingesting research report: {e}")
            return False

    async def ingest_earnings_transcript(self, company_symbol: str, quarter: str, year: str,
                                       transcript_text: str) -> bool:
        """Ingest earnings call transcript"""
        try:
            # Split into chunks
            chunks = self.text_splitter.split_text(transcript_text)

            # Add metadata
            doc_metadata = {
                "source": "earnings_transcript",
                "document_type": "earnings_call",
                "company_symbol": company_symbol,
                "quarter": quarter,
                "year": year,
                "processed_date": datetime.now().isoformat(),
                "chunk_count": len(chunks)
            }

            # Add each chunk to RAG system
            for i, chunk in enumerate(chunks):
                chunk_metadata = {
                    **doc_metadata,
                    "chunk_id": i,
                    "chunk_text_length": len(chunk)
                }

                await self.enhanced_ai.add_financial_document(chunk, chunk_metadata)

            logger.info(f"Ingested earnings transcript for {company_symbol} Q{quarter} {year} ({len(chunks)} chunks)")
            return True

        except Exception as e:
            logger.error(f"Error ingesting earnings transcript: {e}")
            return False

    async def bulk_process_directory(self, directory_path: str,
                                   file_patterns: List[str] = None) -> Dict[str, int]:
        """Process all supported files in a directory"""
        if file_patterns is None:
            file_patterns = ["*.pdf", "*.docx", "*.csv", "*.txt"]

        results = {"processed": 0, "failed": 0, "skipped": 0}
        directory = Path(directory_path)

        for pattern in file_patterns:
            for file_path in directory.glob(pattern):
                try:
                    file_ext = file_path.suffix.lower()

                    if file_ext == ".pdf":
                        success = await self.process_pdf_document(str(file_path))
                    elif file_ext == ".docx":
                        success = await self.process_word_document(str(file_path))
                    elif file_ext == ".csv":
                        success = await self.process_csv_financial_data(str(file_path))
                    elif file_ext == ".txt":
                        with open(file_path, 'r', encoding='utf-8') as f:
                            text = f.read()
                        success = await self.enhanced_ai.add_financial_document(
                            text,
                            {"source": str(file_path), "document_type": "text_file"}
                        )
                    else:
                        results["skipped"] += 1
                        continue

                    if success:
                        results["processed"] += 1
                    else:
                        results["failed"] += 1

                except Exception as e:
                    logger.error(f"Error processing {file_path}: {e}")
                    results["failed"] += 1

        logger.info(f"Bulk processing complete: {results}")
        return results

    async def initialize_sample_data(self):
        """Initialize RAG system with sample financial data"""
        try:
            # Add sample market insights
            sample_insights = [
                """
                Federal Reserve Interest Rate Analysis:
                The Federal Reserve's recent decision to maintain interest rates has significant implications
                for equity markets. Lower rates typically benefit growth stocks while higher rates favor
                value stocks. Current monetary policy suggests continued support for risk assets.
                """,

                """
                Technology Sector Outlook:
                The technology sector continues to show strong fundamentals with increasing digitalization
                trends. Key drivers include cloud computing adoption, AI integration, and cybersecurity
                investments. However, regulatory scrutiny remains a risk factor.
                """,

                """
                Energy Sector Analysis:
                Oil prices have shown volatility due to geopolitical tensions and supply chain disruptions.
                Renewable energy stocks are gaining momentum with increased government support and ESG
                investment flows. Traditional energy companies are focusing on efficiency and clean transitions.
                """,

                """
                Healthcare Investment Themes:
                Healthcare remains defensive with aging demographics driving demand. Biotech innovation
                in areas like gene therapy and personalized medicine offers growth potential. However,
                regulatory approval processes and pricing pressures remain key risks.
                """,

                """
                Financial Services Outlook:
                Banks benefit from rising interest rates through improved net interest margins. However,
                credit quality concerns in commercial real estate and potential recession risks could
                impact profitability. Fintech disruption continues to reshape the industry.
                """
            ]

            for insight in sample_insights:
                await self.enhanced_ai.add_market_insight(
                    insight,
                    {
                        "source": "sample_data",
                        "document_type": "market_insight",
                        "processed_date": datetime.now().isoformat()
                    }
                )

            logger.info("Initialized RAG system with sample financial data")

        except Exception as e:
            logger.error(f"Error initializing sample data: {e}")

# Global instance
rag_processor = RAGDocumentProcessor()

if __name__ == "__main__":
    # Test the RAG processor
    async def test_rag_processor():
        # Initialize with sample data
        await rag_processor.initialize_sample_data()

        # Ingest some SEC filings
        await rag_processor.ingest_sec_filing("AAPL", "10-K")
        await rag_processor.ingest_sec_filing("MSFT", "10-K")

        # Ingest financial news
        news_count = await rag_processor.ingest_financial_news(10)
        print(f"Ingested {news_count} news articles")

    asyncio.run(test_rag_processor())
