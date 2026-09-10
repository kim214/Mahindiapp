package com.maizehealth.assistant

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.Surface
import androidx.compose.ui.Modifier
import com.maizehealth.assistant.navigation.MaizeNavGraph
import com.maizehealth.assistant.ui.theme.MaizeHealthTheme
import com.maizehealth.assistant.ui.theme.SurfaceWhite
import dagger.hilt.android.AndroidEntryPoint

@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            MaizeHealthTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = SurfaceWhite
                ) {
                    MaizeNavGraph()
                }
            }
        }
    }
}
