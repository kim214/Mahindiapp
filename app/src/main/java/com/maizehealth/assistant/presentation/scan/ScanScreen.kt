package com.maizehealth.assistant.presentation.scan

import android.Manifest
import android.content.pm.PackageManager
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageCapture
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Cameraswitch
import androidx.compose.material.icons.filled.PhotoLibrary
import androidx.compose.material.icons.filled.WbSunny
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.hilt.navigation.compose.hiltViewModel
import com.maizehealth.assistant.ui.components.ScanAnalysisLoader
import com.maizehealth.assistant.ui.theme.MaizeGold
import com.maizehealth.assistant.ui.theme.MaizeGreen
import com.maizehealth.assistant.ui.theme.MaizeGreenDark
import com.maizehealth.assistant.ui.theme.ScanOverlayDark
import com.maizehealth.assistant.ui.theme.ScanSurfaceDark
import com.maizehealth.assistant.ui.theme.TextOnGreen

private val scanTips = listOf("Good lighting", "Focus on leaf", "Fill the frame", "Avoid blur")

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ScanScreen(
    onScanComplete: () -> Unit,
    onBack: () -> Unit,
    viewModel: ScanViewModel = hiltViewModel()
) {
    val uiState by viewModel.uiState.collectAsState()
    val context = LocalContext.current
    var hasCameraPermission by remember {
        mutableStateOf(
            ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) ==
                PackageManager.PERMISSION_GRANTED
        )
    }
    var imageCapture by remember { mutableStateOf<ImageCapture?>(null) }
    var lensFacing by remember { mutableIntStateOf(CameraSelector.LENS_FACING_BACK) }
    var errorMessage by remember { mutableStateOf<String?>(null) }

    LaunchedEffect(uiState.errorMessage) {
        if (uiState.errorMessage != null) {
            errorMessage = uiState.errorMessage
        }
    }

    val permissionLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        hasCameraPermission = granted
        if (!granted) errorMessage = "Camera permission is required to scan leaves."
    }

    val galleryLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.PickVisualMedia()
    ) { uri ->
        if (uri != null) {
            val b64 = uriToBase64(context, uri)
            if (b64 != null) {
                errorMessage = null
                viewModel.analyzeImage(b64)
            } else {
                errorMessage = "Could not read the selected image."
            }
        }
    }

    LaunchedEffect(Unit) {
        if (!hasCameraPermission) permissionLauncher.launch(Manifest.permission.CAMERA)
    }

    LaunchedEffect(uiState.isComplete) {
        if (uiState.isComplete) onScanComplete()
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Column {
                        Text("Scan Plant", color = TextOnGreen, fontWeight = FontWeight.Bold)
                        Text(
                            "AI-powered leaf diagnosis",
                            color = TextOnGreen.copy(alpha = 0.7f),
                            style = MaterialTheme.typography.labelSmall
                        )
                    }
                },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Back", tint = TextOnGreen)
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(containerColor = MaizeGreenDark)
            )
        },
        containerColor = ScanOverlayDark
    ) { padding ->
        Box(modifier = Modifier.fillMaxSize().padding(padding)) {
            when {
                uiState.isAnalyzing -> {
                    Box(
                        modifier = Modifier.fillMaxSize().background(ScanSurfaceDark),
                        contentAlignment = Alignment.Center
                    ) {
                        ScanAnalysisLoader(
                            currentStep = uiState.analysisStep,
                            steps = uiState.analysisSteps,
                            forDarkBackground = true
                        )
                    }
                }
                !hasCameraPermission -> {
                    Column(
                        modifier = Modifier.fillMaxSize().padding(32.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                        verticalArrangement = Arrangement.Center
                    ) {
                        Text(
                            errorMessage ?: "Allow camera access to scan maize leaves.",
                            color = TextOnGreen,
                            textAlign = TextAlign.Center,
                            style = MaterialTheme.typography.bodyLarge
                        )
                        Spacer(modifier = Modifier.height(20.dp))
                        Button(
                            onClick = { permissionLauncher.launch(Manifest.permission.CAMERA) },
                            colors = ButtonDefaults.buttonColors(containerColor = MaizeGreen)
                        ) { Text("Allow camera") }
                        Spacer(modifier = Modifier.height(12.dp))
                        Button(
                            onClick = {
                                galleryLauncher.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
                            },
                            colors = ButtonDefaults.buttonColors(containerColor = MaizeGold, contentColor = Color(0xFF1C1B1F))
                        ) { Text("Pick from gallery") }
                    }
                }
                else -> {
                    Column(
                        modifier = Modifier.fillMaxSize().padding(horizontal = 20.dp),
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .weight(1f)
                                .padding(vertical = 12.dp)
                                .clip(RoundedCornerShape(28.dp))
                                .border(2.dp, MaizeGold.copy(alpha = 0.55f), RoundedCornerShape(28.dp)),
                        ) {
                            MaizeCameraPreview(
                                modifier = Modifier.fillMaxSize(),
                                lensFacing = lensFacing,
                                onReady = { capture -> imageCapture = capture },
                            )
                            Box(
                                modifier = Modifier
                                    .fillMaxSize()
                                    .background(
                                        Brush.verticalGradient(
                                            listOf(
                                                Color.Transparent,
                                                Color.Transparent,
                                                Color.Black.copy(alpha = 0.35f)
                                            )
                                        )
                                    )
                            )
                        }

                        Row(
                            modifier = Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            scanTips.forEach { tip ->
                                Surface(
                                    shape = RoundedCornerShape(20.dp),
                                    color = MaizeGold.copy(alpha = 0.15f),
                                    border = androidx.compose.foundation.BorderStroke(1.dp, MaizeGold.copy(alpha = 0.35f))
                                ) {
                                    Row(
                                        modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.spacedBy(6.dp)
                                    ) {
                                        Icon(Icons.Default.WbSunny, null, tint = MaizeGold, modifier = Modifier.size(14.dp))
                                        Text(tip, color = TextOnGreen.copy(alpha = 0.9f), style = MaterialTheme.typography.labelSmall)
                                    }
                                }
                            }
                        }

                        errorMessage?.let { msg ->
                            Surface(
                                shape = RoundedCornerShape(16.dp),
                                color = Color(0xFFB71C1C).copy(alpha = 0.85f),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(top = 8.dp, bottom = 4.dp),
                            ) {
                                Text(
                                    msg,
                                    color = TextOnGreen,
                                    modifier = Modifier.padding(horizontal = 14.dp, vertical = 10.dp),
                                    textAlign = TextAlign.Center,
                                    style = MaterialTheme.typography.bodySmall
                                )
                            }
                        }

                        Text(
                            "Center the maize leaf in the frame",
                            style = MaterialTheme.typography.bodySmall,
                            color = TextOnGreen.copy(alpha = 0.75f),
                            modifier = Modifier.padding(top = 10.dp, bottom = 16.dp)
                        )

                        Row(
                            modifier = Modifier.fillMaxWidth().padding(bottom = 28.dp),
                            horizontalArrangement = Arrangement.SpaceEvenly,
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            IconButton(
                                onClick = {
                                    galleryLauncher.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
                                },
                                modifier = Modifier.size(52.dp).clip(CircleShape).background(MaizeGold.copy(alpha = 0.2f))
                            ) {
                                Icon(Icons.Default.PhotoLibrary, "Gallery", tint = TextOnGreen, modifier = Modifier.size(26.dp))
                            }

                            Box(
                                modifier = Modifier
                                    .size(76.dp)
                                    .clip(CircleShape)
                                    .background(Brush.linearGradient(listOf(MaizeGold, Color(0xFFFFB300))))
                                    .border(4.dp, TextOnGreen.copy(alpha = 0.85f), CircleShape),
                                contentAlignment = Alignment.Center
                            ) {
                                IconButton(
                                    onClick = {
                                        val capture = imageCapture
                                        if (capture == null) {
                                            errorMessage = "Camera not ready yet. Wait a moment and try again."
                                            return@IconButton
                                        }
                                        errorMessage = null
                                        capturePhoto(
                                            context = context,
                                            imageCapture = capture,
                                            onSuccess = { b64 -> viewModel.analyzeImage(b64) },
                                            onError = { err -> errorMessage = err },
                                        )
                                    },
                                    modifier = Modifier.size(76.dp)
                                ) {
                                    Box(
                                        modifier = Modifier.size(58.dp).clip(CircleShape).background(Color.White)
                                    )
                                }
                            }

                            IconButton(
                                onClick = {
                                    lensFacing = if (lensFacing == CameraSelector.LENS_FACING_BACK) {
                                        CameraSelector.LENS_FACING_FRONT
                                    } else {
                                        CameraSelector.LENS_FACING_BACK
                                    }
                                },
                                modifier = Modifier.size(52.dp).clip(CircleShape).background(MaizeGold.copy(alpha = 0.2f))
                            ) {
                                Icon(Icons.Default.Cameraswitch, "Switch", tint = TextOnGreen, modifier = Modifier.size(26.dp))
                            }
                        }
                    }
                }
            }
        }
    }
}
