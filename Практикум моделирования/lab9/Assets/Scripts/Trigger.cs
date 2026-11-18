using UnityEngine;

public class Trigger : MonoBehaviour
{
    void OnTriggerEnter(Collider myTrigger)
    {
        if (myTrigger.gameObject.name == "Cube")
        {
            Debug.Log("Cube went through");
        }
    }
}
