package com.maizehealth.assistant.ui.components

import android.content.res.AssetManager
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import coil.compose.AsyncImage
import coil.request.ImageRequest

fun diseaseToAssetPath(diseaseName: String): String {
    val fileName = diseaseName.replace(" ", "_") + ".jpg"
    return "file:///android_asset/samples/$fileName"
}

fun diseaseAssetExists(assetManager: AssetManager, diseaseName: String): Boolean {
    val fileName = diseaseName.replace(" ", "_") + ".jpg"
    return try {
        assetManager.open("samples/$fileName").close()
        true
    } catch (_: Exception) {
        false
    }
}

@Composable
fun DiseaseSampleImage(
    diseaseName: String,
    modifier: Modifier = Modifier,
    contentScale: ContentScale = ContentScale.Crop
) {
    val context = LocalContext.current
    val assetPath = diseaseToAssetPath(diseaseName)
    val exists = diseaseAssetExists(context.assets, diseaseName)

    if (exists) {
        AsyncImage(
            model = ImageRequest.Builder(context)
                .data(assetPath)
                .crossfade(true)
                .build(),
            contentDescription = diseaseName,
            modifier = modifier.clip(RoundedCornerShape(16.dp)),
            contentScale = contentScale
        )
    }
}

@Composable
fun DiseaseHeroImage(
    diseaseName: String,
    modifier: Modifier = Modifier
) {
    DiseaseSampleImage(
        diseaseName = diseaseName,
        modifier = modifier
            .fillMaxWidth()
            .height(220.dp),
        contentScale = ContentScale.Crop
    )
}
