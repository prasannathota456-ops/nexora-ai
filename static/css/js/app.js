import express from "express";
import cors from "cors";
import dotenv from "dotenv";
import Groq from "groq-sdk";

dotenv.config();

const app = express();

// Middleware
app.use(cors());
app.use(express.json());

// Initialize Groq client
const groq = new Groq({
    apiKey: process.env.GROQ_API_KEY,
});

// Home Route
app.get("/", (req, res) => {
    res.json({
        success: true,
        message: "Nexora AI API is running 🚀",
    });
});

// AI Chat Route
app.post("/api/chat", async (req, res) => {
    try {
        const { message } = req.body;

        // Validate input
        if (!message || typeof message !== "string") {
            return res.status(400).json({
                success: false,
                error: "Message is required.",
            });
        }

        // Call Groq API
        const completion = await groq.chat.completions.create({
            model: "llama-3.3-70b-versatile",
            messages: [
                {
                    role: "system",
                    content:
                        "You are Nexora AI, a professional business and CRM assistant. Provide clear, concise, and helpful responses.",
                },
                {
                    role: "user",
                    content: message,
                },
            ],
            temperature: 0.7,
            max_tokens: 1024,
        });

        res.status(200).json({
            success: true,
            response: completion.choices[0]?.message?.content || "",
        });
    } catch (error) {
        console.error("Groq Error:", error);

        res.status(500).json({
            success: false,
            error: "Internal Server Error",
            details: error.message,
        });
    }
});

// 404 Handler
app.use((req, res) => {
    res.status(404).json({
        success: false,
        error: "Route not found",
    });
});

// Start Server
const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
    console.log(`🚀 Server running at http://localhost:${PORT}`);
});