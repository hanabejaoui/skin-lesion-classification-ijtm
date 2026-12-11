
const express = require("express");
const path = require("path");
const multer = require("multer");
const session = require("express-session");
const bcrypt = require("bcryptjs");
const { spawn } = require("child_process");
const fs = require("fs");
const crypto = require("crypto");

const db = require("./db/database");

const app = express();
const PORT = process.env.PORT || 3000;

// Upload directory
const uploadsDir = path.join(__dirname, "uploads");

if (!fs.existsSync(uploadsDir)) {
  fs.mkdirSync(uploadsDir, { recursive: true });
}

// Middleware
app.use(express.json());

app.use(
  session({
    secret: process.env.SESSION_SECRET || crypto.randomBytes(32).toString("hex"),
    resave: false,
    saveUninitialized: false,
    cookie: {
      httpOnly: true,
      sameSite: "lax"
    }
  })
);

app.use(express.static(path.join(__dirname, "public")));

// Authentication middleware
function requireLogin(req, res, next) {
  if (!req.session.userId) {
    return res.status(401).json({
      error: "Not authenticated"
    });
  }
  next();
}

// File upload configuration
const upload = multer({
  storage: multer.diskStorage({
    destination: (req, file, cb) => {
      cb(null, uploadsDir);
    },
    filename: (req, file, cb) => {
      const filename =
        crypto.randomUUID() + ".jpg";
      cb(null, filename);
    }
  }),
  limits: {
    fileSize: 10 * 1024 * 1024
  },
  fileFilter: (req, file, cb) => {
    if (file.mimetype !== "image/jpeg") {
      return cb(new Error("Only JPEG images are supported"));
    }
    cb(null, true);
  }
});

// Register
app.post("/register", async (req, res) => {
  const { email, password } = req.body;

  if (!email || !password) {
    return res.status(400).json({
      error: "Missing fields"
    });
  }

  try {
    const hashedPassword =
      await bcrypt.hash(password, 10);

    db.run(
      "INSERT INTO users (email, password) VALUES (?, ?)",
      [email, hashedPassword],
      function (err) {
        if (err) {
          return res.status(400).json({
            error: "User already exists"
          });
        }

        res.json({
          message: "User registered successfully"
        });
      }
    );
  } catch (err) {
    res.status(500).json({
      error: "Server error"
    });
  }
});

// Login
app.post("/login", (req, res) => {
  const { email, password } = req.body;

  if (!email || !password) {
    return res.status(400).json({
      error: "Missing credentials"
    });
  }

  db.get(
    "SELECT * FROM users WHERE email = ?",
    [email],
    async (err, user) => {
      if (err || !user) {
        return res.status(401).json({
          error: "Invalid email or password"
        });
      }

      try {
        const match = await bcrypt.compare(
          password, user.password
        );

        if (!match) {
          return res.status(401).json({
            error: "Invalid email or password"
          });
        }

        req.session.userId = user.id;
        req.session.email = user.email;

        res.json({
          message: "Login successful"
        });
      } catch (error) {
        res.status(500).json({
          error: "Login failed"
        });
      }
    }
  );
});

// Logout
app.post("/logout", (req, res) => {
  req.session.destroy(() => {
    res.json({
      message: "Logged out"
    });
  });
});

// Check authentication
app.get("/check-auth", (req, res) => {
  if (req.session.userId) {
    res.sendStatus(200);
  } else {
    res.sendStatus(401);
  }
});

// Prediction
app.post(
  "/predict",
  requireLogin,
  upload.single("image"),
  (req, res) => {
    const backendStart = process.hrtime.bigint();

    if (!req.file) {
      return res.status(400).json({
        error: "No image uploaded"
      });
    }

    const imagePath = req.file.path;

    const pythonExe = path.join(
      __dirname, "venv", "Scripts", "python.exe"
    );

    const pythonScript = path.join(
      __dirname, "ML", "predict.py"
    );

    const pythonProcess = spawn(
      pythonExe,
      [pythonScript, imagePath]
    );

    let resultData = "";
    let errorData = "";
    let responseSent = false;

    function cleanup() {
      fs.unlink(imagePath, (err) => {
        if (err && err.code !== "ENOENT") {
          console.error("Cleanup error:", err);
        }
      });
    }

    pythonProcess.stdout.on("data", (data) => {
      resultData += data.toString();
    });

    pythonProcess.stderr.on("data", (data) => {
      errorData += data.toString();
    });

    pythonProcess.on("error", (err) => {
      console.error("Python start error:", err);

      if (!responseSent) {
        responseSent = true;
        res.status(500).json({
          error: "Prediction service failed to start"
        });
      }
    });

    pythonProcess.on("close", (code) => {
      cleanup();

      if (responseSent) return;

      if (code !== 0) {
        console.error("Python error:", errorData);
        responseSent = true;

        return res.status(500).json({
          error: "Prediction failed"
        });
      }

      try {
        const result = JSON.parse(
          resultData.trim()
        );

        const backendMs =
          Number(
            process.hrtime.bigint() - backendStart
          ) / 1e6;

        result.backend_latency_ms =
          Number(backendMs.toFixed(2));

        console.log({
          model: result.model,
          inference_ms: result.inference_latency_ms,
          backend_ms: result.backend_latency_ms
        });

        responseSent = true;
        res.json(result);

      } catch (err) {
        console.error(
          "Prediction response error:", err
        );

        responseSent = true;

        res.status(500).json({
          error: "Prediction parsing failed"
        });
      }
    });
  }
);

// Handle upload errors
app.use((err, req, res, next) => {
  console.error("Request error:", err.message);

  if (err instanceof multer.MulterError) {
    return res.status(400).json({
      error: err.message
    });
  }

  res.status(400).json({
    error: err.message || "Invalid request"
  });
});

// Start server
app.listen(PORT, () => {
  console.log(
    `Server running at http://localhost:${PORT}`
  );
});
