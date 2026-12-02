using UnityEngine;

public class Rotate_Wrist : MonoBehaviour
{
    public float rotateSpeed = 25f;

    void FixedUpdate()
    {
        // Îñü X
        if (Input.GetKey(KeyCode.Q))
        {
            transform.Rotate(Vector3.left * rotateSpeed * Time.fixedDeltaTime, Space.Self);
        }
        if (Input.GetKey(KeyCode.E))
        {
            transform.Rotate(Vector3.right * rotateSpeed * Time.fixedDeltaTime, Space.Self);
        }

        // Îñü Y
        if (Input.GetKey(KeyCode.R))
        {
            transform.Rotate(Vector3.down * rotateSpeed * Time.fixedDeltaTime, Space.Self);
        }
        if (Input.GetKey(KeyCode.F))
        {
            transform.Rotate(Vector3.up * rotateSpeed * Time.fixedDeltaTime, Space.Self);
        }

        // Îñü Z
        if (Input.GetKey(KeyCode.T))
        {
            transform.Rotate(Vector3.back * rotateSpeed * Time.fixedDeltaTime, Space.Self);
        }
        if (Input.GetKey(KeyCode.G))
        {
            transform.Rotate(Vector3.forward * rotateSpeed * Time.fixedDeltaTime, Space.Self);
        }
    }
}